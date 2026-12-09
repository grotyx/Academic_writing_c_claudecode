#!/usr/bin/env python3
"""Adversarial peer review by any mix of reviewers the user chooses.

Deterministic helper for /critical-review. Reviewers are `agent[:model]` specs:
openrouter:<model id> (any OpenRouter model), claude, codex, opencode, muse, agy
(local CLIs, each with an optional model). It returns their raw findings; merging
and severity ranking are done by the orchestrating agent, not here.

Defaults come from the user's settings (`manuwright config`), stored in
$MANUWRIGHT_HOME/config.json (default ~/.manuwright/config.json):
  main_model                 model that writes the manuscript (reviewers using it are flagged
                             as not independent)
  review.reviewers           default reviewer specs, e.g. ["codex", "opencode", "openrouter"]
  review.openrouter_models   models used for a bare "openrouter" spec
  review.<agent>_model       default model per local CLI (claude, codex, opencode, muse, agy);
                             unset: Codex GPT-6.2-Sol, Antigravity Gemini 4 Neon (DEFAULT_MODELS)
With no reviewers chosen anywhere, the subscription CLIs on this computer review (auto_reviewers):
those other than the writing model's, each with its default model, and a second model of the same CLI
when only one is installed, so one subscription still gives two opinions without an API key.
Role "verifier" runs the gate verifiers of docs/verifier_prompt_templates.md (constraint, citation,
data, logic) through these reviewers, for a gate verified by a model other than the writer.
Local CLI reviewers run in an empty temporary folder with read-only or plan modes where the CLI
offers one, so they cannot touch the paper.
"""

from __future__ import annotations

import hashlib
import re
from datetime import datetime, timezone
import argparse
import json
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

import requests

OPENROUTER_URL = "https://openrouter.ai/api/v1/chat/completions"

# Adversarial prompts live in scripts/critical_prompts/<role>.txt so that this
# script, the protocol doc, and the Claude/Codex reviewers all share one source.
PROMPT_DIR = Path(__file__).resolve().parent / "critical_prompts"
# manuscript = senior peer-reviewer pass; response = reviewer-response pass;
# editor = high-impact-tier editor desk-screen (clinical validity / scope fit /
# additional validation), a deliberately higher bar than the target journal;
# journal = the editor of ONE named journal (or a candidate list), judging scope fit from
# that journal's profile and PubMed record (scripts/journal_fit.py builds the packet).
# verifier = the four gate verifiers of docs/verifier_prompt_templates.md, read from that file.
ROLES = ("manuscript", "response", "editor", "journal", "verifier")
DOCS = Path(__file__).resolve().parent.parent / "docs"  # repository and installed engine alike
VERIFIERS = ("Constraint-Compliance", "Semantic-Citation", "Data-Interpretation", "Logic-Redundancy")

# Independent review defaults (the owner's choice, 2026-12-09); `manuwright config set review.<agent>-model` overrides.
DEFAULT_MODELS = {"codex": "gpt-6.2-sol", "agy": "gemini-4-neon-high"}
# The second opinion when the only reviewer CLI is one subscription: another model of the same CLI.
SECOND_MODELS = {"codex": "gpt-6.2-astra", "agy": "gemini-4-carbon-high"}
WRITER_AGENT = {"anthropic": "claude", "openai": "codex", "google": "agy"}
PROVIDER = {"claude": "anthropic", "codex": "openai", "agy": "google"}

# Pseudo model id routing to the local Claude Code CLI reviewer (claude -p).
CLAUDE_MODEL_ID = "claude-cli"
CODEX_MODEL_ID = "codex-cli"
LOCAL_AGENTS = ("claude", "codex", "opencode", "muse", "agy")
LEGACY_IDS = {CLAUDE_MODEL_ID: "claude", CODEX_MODEL_ID: "codex"}


def settings() -> dict:
    try:
        home = Path(os.environ.get("MANUWRIGHT_HOME") or Path.home() / ".manuwright")
        return json.loads((home / "config.json").read_text(encoding="utf-8"))
    except (OSError, ValueError, RuntimeError):  # RuntimeError: no home directory (bare CI env)
        return {}


def saved_openrouter_key() -> str | None:
    """The key `manuwright setup` saved (owner-only file); the environment variable wins."""
    try:
        home = Path(os.environ.get("MANUWRIGHT_HOME") or Path.home() / ".manuwright")
        data = json.loads((home / "secrets.json").read_text(encoding="utf-8"))
        return data.get("openrouter_api_key") if isinstance(data, dict) else None
    except (OSError, ValueError, RuntimeError):
        return None


def parse_reviewer(spec: str) -> tuple[str, str | None]:
    """'codex' -> ('codex', None); 'opencode:openai/gpt-x' -> ('opencode', 'openai/gpt-x');
    'openrouter:deepseek/x' or a bare OpenRouter id 'deepseek/x' -> ('openrouter', 'deepseek/x')."""
    spec = spec.strip()
    if spec in LEGACY_IDS:
        return LEGACY_IDS[spec], None
    agent, _, model = spec.partition(":")
    if agent in LOCAL_AGENTS or agent == "openrouter":
        return agent, (model or None)
    return "openrouter", spec


def company(model: str | None) -> str | None:
    """The company behind a model id: 'anthropic/claude-x', 'claude-opus-5-5', 'openai/gpt-x', 'gemini-4-neon'."""
    if not model:
        return None
    name = model.lower()
    if name in WRITER_AGENT:  # --writer claude|codex|agy is given as the agent
        return name
    if name in PROVIDER:
        return PROVIDER[name]
    for marks, firm in ((("claude", "anthropic"), "anthropic"), (("gpt", "openai", "codex", "o3", "o4"), "openai"),
                        (("gemini", "google"), "google")):
        if any(m in name.split("/")[0] or name.startswith(m) for m in marks):
            return firm
    return name.split("/")[0] if "/" in name else None


def provider(agent: str, model: str | None) -> str:
    """The reviewer's company, from the model when one is given (agy also runs Claude models)."""
    return company(model) or PROVIDER.get(agent) or "unknown"


def auto_reviewers(writer: str | None, config: dict | None = None) -> list[str]:
    """Reviewer specs when none are chosen: subscription CLIs on this computer, not the writer's company."""
    review = (config or {}).get("review", {})
    installed = [a for a in ("codex", "agy") if shutil.which(a)]  # never Claude: it usually writes
    others = [a for a in installed if PROVIDER[a] != writer]
    # only the writer's own CLI (e.g. ChatGPT only): its two models still give two opinions, flagged below
    found = others or [a for a in installed if a in SECOND_MODELS]
    specs = list(found)  # bare: expand_reviewers applies review.<agent>_model, else DEFAULT_MODELS
    if len(found) == 1 and found[0] in SECOND_MODELS:
        agent = found[0]
        primary = review.get(f"{agent}_model") or DEFAULT_MODELS[agent]
        second = SECOND_MODELS[agent] if SECOND_MODELS[agent] != primary else DEFAULT_MODELS[agent]
        if second != primary:
            specs.append(f"{agent}:{second}")
    return specs


def provider_notes(reviewers: list[tuple[str, str | None]], writer: str | None) -> list[str]:
    """Plain warnings when the reviewers are less independent than they look."""
    notes = []
    providers = {provider(a, m) for a, m in reviewers}
    if len(reviewers) > 1 and len(providers) == 1:
        notes.append(f"all reviewers are {next(iter(providers))} models: they are less independent of each other")
    if not writer:
        notes.append("the writing model is unknown (set main-model or pass --writer): independence not checked")
    elif writer in providers:
        notes.append(f"a reviewer is from the writing model's company ({writer}): not an independent review")
    return notes


def expand_reviewers(specs: list[str], config: dict) -> list[tuple[str, str | None]]:
    """Apply per-agent default models and expand a bare 'openrouter' to the configured list."""
    review = config.get("review", {})
    out: list[tuple[str, str | None]] = []
    for spec in specs:
        agent, model = parse_reviewer(spec)
        if agent == "openrouter" and not model:
            models = review.get("openrouter_models") or load_models(Path(__file__).with_name("critical_models.txt"))
            out += [("openrouter", m) for m in models]
            continue
        out.append((agent, model or review.get(f"{agent}_model") or DEFAULT_MODELS.get(agent)))
    return list(dict.fromkeys(out))


def reviewer_id(agent: str, model: str | None) -> str:
    if agent == "openrouter":
        return model or "openrouter"
    if model is None and agent in ("claude", "codex"):
        return f"{agent}-cli"  # historical ids kept for existing outputs
    return f"{agent}:{model}" if model else agent


def not_independent(reviewers: list[tuple[str, str | None]], main_model: str | None) -> list[str]:
    """Reviewers whose model is the main writing model: their review is not independent."""
    if not main_model:
        return []
    def key(model: str) -> str:  # "anthropic/claude-opus-5.5" and "claude-opus-5-5" are the same model
        return model.lower().rsplit("/", 1)[-1].split(":")[0].replace(".", "-")
    main = key(main_model)

    def same(agent: str, model: str | None) -> bool:
        if model and key(model) == main:
            return True
        if agent == "claude" and "claude" in main:
            # the claude CLI with no model, or an alias ("opus", "sonnet"), may be the writing model itself
            return not model or key(model) in main.split("-")
        return False
    return [reviewer_id(a, m) for a, m in reviewers if same(a, m)]


def verifier_template(plan: bool = False) -> str:
    """The four gate verifiers in one prompt, taken from docs/verifier_prompt_templates.md (one source).
    plan: the Phase 3 gate on drafts/draft_plan.md, the citation verifier alone on its Claim->Citation mapping."""
    doc = (DOCS / "verifier_prompt_templates.md").read_text(encoding="utf-8")
    def section(title: str) -> str:
        found = re.search(rf"^## {re.escape(title)}\n(.*?)(?=^## |\Z)", doc, re.S | re.M)
        if not found:
            raise ValueError(f"verifier_prompt_templates.md has no section {title!r}")
        return found.group(1).strip()
    if plan:
        return "\n\n".join([
            "You are an independent verifier of a manuscript plan (drafts/draft_plan.md) before drafting starts. "
            "Check its Claim->Citation mapping: for each claim, whether the cited evidence entry supports it. The "
            "plan is not manuscript prose, and its approval box is ticked only after this check: judge neither.",
            "## Rules\n" + section("Non-Negotiable Verifier Rules"),
            "## Output schema\n" + section("Common Output Schema"),
            "## Semantic-Citation verifier\n" + section("Semantic-Citation Verifier"),
            "Answer with exactly one YAML block with gate_check_key citation, and nothing else.\n\n---\n{target}"])
    parts = ["You are an independent verifier of an academic manuscript, run as four verifiers in turn. "
             "The artifact and every source file follow at the end.",
             "## Rules\n" + section("Non-Negotiable Verifier Rules"),
             "## Scope\n" + section("Scope Of A Gate Run"),
             "## Output schema\n" + section("Common Output Schema")]
    for name in VERIFIERS:  # the whole section: what it is for, its required inputs, its prompt
        parts.append(f"## {name} verifier\n" + section(f"{name} Verifier"))
    parts.append("Answer with exactly four YAML blocks in the order above (" + ", ".join(VERIFIERS)
                 + "), with gate_check_key constraint, citation, numbers and logic respectively, separated by a "
                 "line containing only ---, and nothing else.\n\n---\n{target}")
    return "\n\n".join(parts)


RULE_SOURCES = [DOCS.parent / "WORKFLOW.md", DOCS / "drafting_protocol.md", DOCS / "section_templates.md"]
TERMINOLOGY = DOCS.parent / "Style" / "terminology.md"
GATE_KEYS = {"constraint", "citation", "numbers", "logic"}


def sibling(name: str):
    """A checker in this folder (scripts/<name>.py), imported once."""
    if str(Path(__file__).resolve().parent) not in sys.path:
        sys.path.insert(0, str(Path(__file__).resolve().parent))
    return __import__(name)


def paper_root(target: Path) -> Path | None:
    return sibling("check_gate").paths.paper_root(target.resolve().parent)


def terminology_for(target: Path) -> Path:
    """The paper's wording registry (project.json "terminology", else Style/terminology.md); the engine's when none."""
    root = paper_root(target)
    if root is None:
        return TERMINOLOGY
    registry = sibling("library_sync").paper_terminology(root)  # same resolver the lint and the library use
    return registry if registry and registry.is_file() else TERMINOLOGY


def method_sources(target: Path) -> list[Path]:
    """Methods and Results claim software, versions and analysis steps: the analysis scripts and the environment
    lock let the verifiers check them (without them those claims can only be NOT_ENOUGH_INFORMATION)."""
    root = paper_root(target)
    if root is None or not re.search(r"method|result", target.name, re.I):
        return []
    paths = sibling("check_gate").paths
    data = root / "data"
    below = paths.parts(root, target.resolve()) or ()
    if len(below) > 2 and below[0] == "drafts" and (root / "data" / target.resolve().relative_to(root).parts[1]).is_dir():
        data = root / "data" / target.resolve().relative_to(root).parts[1]  # one paper of several: its own data/<paper>/
    lock = data / "environment.lock.txt"
    return paths.files(data / "py", ".py") + ([lock] if lock.is_file() and not lock.is_symlink() else [])


def ledger_entry(artifact: Path, results: dict, expected: set, earlier_runs: int) -> str:
    """A gate ledger block from these verdicts: a check is PASS only when every model says PASS. round counts the
    earlier runs on this artifact in the same --out folder (0 = the first verdict)."""
    gate = sibling("check_gate")
    verdicts = {key: [] for key in sorted(expected)}
    for text in results.values():
        for block in re.split(r"^---\s*$", text, flags=re.M):
            key = re.search(r"^\s*gate_check_key:\s*([a-z_]+)", block, re.M)
            status = re.search(r"^\s*status:\s*(PASS|FAIL)\b", block, re.M)
            if key and status and key.group(1) in verdicts:
                verdicts[key.group(1)].append(status.group(1))
    checks = {k: "PASS" if v and all(x == "PASS" for x in v) else "FAIL" for k, v in verdicts.items()}
    overall = "PASS" if all(v == "PASS" for v in checks.values()) else "FAIL"
    lines = [f"artifact: {artifact.as_posix()}", f"status: {overall}", "checks:"]
    lines += [f"  {k}: {v}" for k, v in checks.items()]
    lines += ["provenance:", f"  artifact: {gate.sha256_file(artifact)}", f"round: {earlier_runs}",
              "verifier_model: " + ", ".join(results), f"timestamp: {datetime.now(timezone.utc).isoformat()}"]
    return "```yaml\n" + "\n".join(lines) + "\n```\n"


def is_plan(target: Path) -> bool:
    return target.name == "draft_plan.md"


def verifier_inputs_missing(contexts: list[Path], plan: bool = False) -> list[str]:
    """The paper's own sources the verifiers require (verifier_prompt_templates.md)."""
    names = [p.name for p in contexts]
    if plan:
        return [] if "evidence.md" in names else ["knowledge/evidence.md"]
    need = [("drafts/draft_plan.md", lambda: "draft_plan.md" in names),
            ("knowledge/evidence.md", lambda: "evidence.md" in names),
            ("data/analysis_plan.md", lambda: "analysis_plan.md" in names),
            ("a results/*.csv", lambda: any(n.endswith(".csv") for n in names))]
    return [label for label, present in need if not present()]


def verifier_output_problem(text: str, expected: set[str] = GATE_KEYS) -> str | None:
    """None when the reply holds the expected verdicts, one per gate check, each PASS or FAIL."""
    keys = re.findall(r"^\s*gate_check_key:\s*([a-z_]+)", text, re.M)
    statuses = re.findall(r"^\s*status:\s*(PASS|FAIL)\b", text, re.M)
    if sorted(keys) != sorted(expected):
        return "expected one verdict each for " + ", ".join(sorted(expected)) + f", got {keys or 'none'}"
    if len(statuses) != len(expected):
        return f"expected {len(expected)} PASS/FAIL statuses, got {len(statuses)}"
    return None


def build_prompt(role: str, target_text: str) -> str:
    if role in ("verifier", "plan-verifier"):
        template = verifier_template(plan=role == "plan-verifier")
    else:
        prompt_file = PROMPT_DIR / f"{role}.txt"
        if not prompt_file.exists():
            raise ValueError(f"unknown role: {role}")
        template = prompt_file.read_text(encoding="utf-8")
    # Use replace (not str.format) so literal braces in the prompt or target
    # text -- e.g. JSON or LaTeX examples -- never crash the substitution.
    return template.replace("{target}", target_text)


def call_model(model_id: str, prompt: str, api_key: str, timeout: int = 120) -> str:
    response = requests.post(
        OPENROUTER_URL,
        headers={"Authorization": f"Bearer {api_key}"},
        json={"model": model_id, "messages": [{"role": "user", "content": prompt}]},
        timeout=timeout,
    )
    response.raise_for_status()
    data = response.json()
    return data["choices"][0]["message"]["content"]


def call_claude_cli(prompt: str, timeout: int = 240, model: str | None = None) -> str:
    """Run the local Claude Code CLI in headless print mode as a reviewer.

    Lets a non-Claude-Code caller (e.g. Codex or a plain shell) obtain Claude's
    adversarial review by shelling out to `claude -p`. The prompt is piped via
    stdin to avoid command-length limits on large manuscripts.
    """
    with tempfile.TemporaryDirectory(prefix="review-") as tmp:  # never the paper folder (its CLAUDE.md, hooks, data)
        proc = subprocess.run(
            [exe("claude"), "-p", "--bare", "--tools", "", "--disallowedTools", "mcp__*"] + (["--model", model] if model else []),
            input=prompt,
            text=True,
            encoding="utf-8",
            capture_output=True,
            timeout=timeout,
            cwd=tmp,
        )
    if proc.returncode != 0:
        raise RuntimeError(proc.stderr.strip() or f"claude CLI exited {proc.returncode}")
    out = proc.stdout.strip()
    if not out:
        raise RuntimeError("claude CLI returned empty output")
    return out


def call_codex_cli(prompt: str, timeout: int = 900, model: str | None = None) -> str:
    with tempfile.TemporaryDirectory(prefix="review-") as tmp:
        proc = subprocess.run([exe("codex"), "exec", "--sandbox", "read-only", "--skip-git-repo-check"]
                              + (["-m", model] if model else []) + ["-"], cwd=tmp,
                              input=prompt, text=True, encoding="utf-8", capture_output=True, timeout=timeout)
    if proc.returncode or not proc.stdout.strip():
        raise RuntimeError("codex CLI failed or returned empty output")
    return proc.stdout.strip()


def exe(name: str) -> str:
    """Full path, so Windows runs an npm .cmd shim (CreateProcess finds only .exe by bare name)."""
    return shutil.which(name) or name


def local_argv(agent: str, model: str | None, prompt_file: Path, workdir: Path) -> tuple[list[str], str | None]:
    """argv and stdin for a local CLI reviewer (claude and codex have their own functions)."""
    if agent == "opencode":  # read-only "plan" agent; any provider/model the user configured
        return ([exe("opencode"), "run", "--agent", "plan", "--dir", str(workdir)] + (["-m", model] if model else [])
                + ["-f", str(prompt_file), "--", "Follow the instructions in the attached file. Reply with the review only."], None)
    if agent == "muse":  # no read-only mode: empty workspace, no web tools, no personal context
        return ([exe("muse"), "exec", "--prompt-file", str(prompt_file), "--workspace", str(workdir),
                 "--disable-web-tools", "--no-foreign-personal-context"] + (["--model", model] if model else []), None)
    if agent == "agy":  # plan mode inside the sandbox; it reads no stdin, and a long -p overflows Windows' command line
        return ([exe("agy"), "--mode", "plan", "--sandbox"] + (["--model", model] if model else [])
                + ["-p", f"Read the file {prompt_file.name} in the current folder and follow its instructions. "
                   "Reply with the answer only."], None)
    raise ValueError(f"unknown local reviewer: {agent}")


def call_local_cli(agent: str, prompt: str, model: str | None = None, timeout: int = 900) -> str:
    if agent == "claude":
        return call_claude_cli(prompt, model=model)
    if agent == "codex":
        return call_codex_cli(prompt, model=model)
    # Everything the reviewer needs is in the prompt. Headless CLIs cannot ask for tool permission
    # (agy then exits with no output), so ask for a text-only answer instead of granting tools.
    prompt = ("Everything you need is included below. Do not run tools, shell commands or other file reads; "
              "answer in plain text only.\n\n" + prompt)
    with tempfile.TemporaryDirectory(prefix="review-") as tmp:
        workdir = Path(tmp) / "work"
        workdir.mkdir()
        prompt_file = workdir / "review_prompt.md"  # inside the workspace: agy may read only there
        prompt_file.write_text(prompt, encoding="utf-8")
        argv, stdin = local_argv(agent, model, prompt_file, workdir)
        proc = subprocess.run(argv, cwd=workdir, input=stdin, text=True, encoding="utf-8",
                              capture_output=True, timeout=timeout)
    if proc.returncode or not proc.stdout.strip():
        raise RuntimeError(f"{agent} CLI failed or returned empty output: {proc.stderr.strip()[-300:]}")
    return proc.stdout.strip()


def run_critical_review(
    target_text: str, models: list[str], role: str, api_key: str | None, failures: dict | None = None
) -> dict[str, str]:
    prompt = build_prompt(role, target_text)
    results: dict[str, str] = {}
    for model_id in models:
        agent, model = parse_reviewer(model_id)
        try:
            if model_id == CLAUDE_MODEL_ID:
                results[model_id] = call_claude_cli(prompt)
            elif model_id == CODEX_MODEL_ID:
                results[model_id] = call_codex_cli(prompt)
            elif agent in LOCAL_AGENTS:
                results[model_id] = call_local_cli(agent, prompt, model)
            elif not api_key:
                raise RuntimeError("OPENROUTER_API_KEY not set")
            else:
                results[model_id] = call_model(model, prompt, api_key)
            if not isinstance(results[model_id], str) or not results[model_id].strip():
                results.pop(model_id, None)
                raise RuntimeError("empty review response")
        except Exception as exc:  # noqa: BLE001 - one model's failure must not abort
            if failures is not None:
                failures[model_id] = type(exc).__name__
            print(f"warning: model {model_id} unavailable/failed ({type(exc).__name__})", file=sys.stderr)
    return results


def load_models(path: str | Path) -> list[str]:
    lines = Path(path).read_text(encoding="utf-8").splitlines()
    return [
        line.strip()
        for line in lines
        if line.strip() and not line.strip().startswith("#")
    ]


def build_arg_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Adversarial critical review (OpenRouter models + optional local Claude CLI)."
    )
    parser.add_argument("--target", required=True, type=Path, help="Target text file")
    parser.add_argument("--models", help="Comma-separated OpenRouter model IDs")
    parser.add_argument("--models-file", type=Path, help="File with one model ID per line")
    parser.add_argument("--role", choices=ROLES, default="manuscript")
    parser.add_argument(
        "--include-claude",
        action="store_true",
        help="Also run the local `claude` CLI (Claude Code, headless) as a reviewer "
        "-- use when invoking from Codex or a plain shell.",
    )
    parser.add_argument("--include-codex", action="store_true", help="Read-only Codex CLI review")
    parser.add_argument(
        "--reviewers",
        help="Comma-separated reviewer specs agent[:model]: openrouter:<id>, claude, codex, opencode, muse, agy "
        "(e.g. codex,opencode:openai/gpt-x,openrouter:deepseek/deepseek-v4-pro). Default: review.reviewers "
        "from `manuwright config`.",
    )
    parser.add_argument("--context", type=Path, action="append", default=[], help="Explicit approved review packet/source files (repeatable)")
    parser.add_argument("--out", type=Path, help="Directory to write per-model raw responses")
    parser.add_argument("--writer", help="Who wrote the text (claude, codex, agy, or a model id); default: main-model")
    parser.add_argument("--yes", action="store_true",
                        help="The author agreed to send the text to the reviewers found on this computer")
    return parser


def main() -> int:
    args = build_arg_parser().parse_args()

    config = settings()
    specs = [m.strip() for m in (args.reviewers or "").split(",") if m.strip()]
    if args.models:
        specs += [m.strip() for m in args.models.split(",") if m.strip()]
    elif args.models_file:
        specs += load_models(args.models_file)
    if args.include_claude:
        specs.append("claude")
    if args.include_codex:
        specs.append("codex")
    writer = company(args.writer or config.get("main_model"))
    auto = False
    if not specs:
        specs = config.get("review", {}).get("reviewers")
        if specs is None:  # never chosen (a saved empty list is an opt-out): the CLIs on this computer
            specs, auto = auto_reviewers(writer, config), True
    reviewers = expand_reviewers(specs, config)
    models = [reviewer_id(a, m) if a != "openrouter" else m for a, m in reviewers]
    if not models:
        print("error: no reviewer: install Codex or Antigravity (a model other than the writer's), "
              "choose with --reviewers, or set defaults: manuwright config set review.reviewers codex,agy", file=sys.stderr)
        return 2
    if auto and not args.yes:  # nobody chose these reviewers: the author agrees before the text leaves
        print("The text and its sources would go to: " + ", ".join(models) + ". Ask the author; when they agree, "
              "run again with --yes (or save reviewers: manuwright setup).", file=sys.stderr)
        return 3
    flagged = not_independent(reviewers, config.get("main_model"))
    for rid in flagged:
        print(f"warning: reviewer {rid} uses the main writing model ({config.get('main_model')}); "
              "its review is not independent", file=sys.stderr)
    notes = provider_notes(reviewers, writer)
    for note in notes:
        print(f"warning: {note}", file=sys.stderr)

    api_key = os.environ.get("OPENROUTER_API_KEY") or saved_openrouter_key()

    # the Phase 3 gate on the plan: its Claim->Citation mapping only (verification_protocol.md §7)
    role = "plan-verifier" if args.role == "verifier" and is_plan(args.target) else args.role
    expected = {"citation"} if role == "plan-verifier" else GATE_KEYS
    target_bytes = args.target.read_bytes()
    target_text = target_bytes.decode("utf-8")
    if args.role == "verifier":  # the schema's artifact field names the file (plan too)
        target_text = f"ARTIFACT: {args.target}\n{target_text}"
    sources = {str(args.target): hashlib.sha256(target_bytes).hexdigest()}
    contexts = list(args.context)
    if args.role == "verifier":
        missing = verifier_inputs_missing(contexts, plan=role == "plan-verifier")
        if missing:
            print("error: the verifiers need these sources as --context: " + "; ".join(missing), file=sys.stderr)
            return 2
        if role == "verifier":  # the project rules and vocabulary the constraint verifier names
            registry = terminology_for(args.target)
            contexts += RULE_SOURCES + ([registry] if registry.is_file()
                                        and "terminology.md" not in [c.name for c in contexts] else [])
            given = {c.resolve() for c in contexts}
            contexts += [p for p in method_sources(args.target) if p.resolve() not in given]
    for path in contexts:
        content_bytes = path.read_bytes()
        content = content_bytes.decode("utf-8")
        sources[str(path)] = hashlib.sha256(content_bytes).hexdigest()
        target_text += f"\n\nSOURCE: {path.name}\n{content}"
    if len(target_text.encode("utf-8")) > 500_000:
        print("error: review packet exceeds 500 KB", file=sys.stderr)
        return 2
    failures = {}
    results = run_critical_review(target_text, models, role, api_key, failures)
    unusable = {}  # kept beside run.json so the cause (format, refusal, cut-off reply) can be read
    if args.role == "verifier":  # a reply without the expected verdicts is no review at all
        for model_id, text in list(results.items()):
            problem = verifier_output_problem(text, expected)
            if problem:
                failures[model_id] = f"unusable verifier output: {problem}"
                print(f"warning: {model_id}: unusable verifier output ({problem})", file=sys.stderr)
                unusable[model_id] = results.pop(model_id)
    manifest = {"status": "complete" if len(results) == len(models) else "partial" if results else "failed",
                "requested": models, "completed": list(results), "failures": failures,
                "sources": sources, "role": role, "main_model": config.get("main_model"),
                "not_independent": flagged, "provider_notes": notes,
                "created_at": datetime.now(timezone.utc).isoformat(),
                "scope": "advisory; does not constitute a semantic gate PASS"}

    if args.out:
        from uuid import uuid4
        run_dir = args.out / (datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ") + "_" + uuid4().hex[:8])
        run_dir.mkdir(parents=True, exist_ok=False)
        manifest["output"] = str(run_dir)
        for model_id, text in [*results.items(), *((m, t) for m, t in unusable.items())]:
            safe = re.sub(r"[^A-Za-z0-9_.-]", "_", model_id).strip(".") + "_" + hashlib.sha256(model_id.encode()).hexdigest()[:8]
            name = f"{safe}.unusable.md" if model_id in unusable else f"{safe}.md"
            (run_dir / name).write_text(text, encoding="utf-8")

        (run_dir / "run.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
        if args.role == "verifier" and len(results) == len(models):  # ready to append to review/gates/<phase>.GATE.md
            earlier = sum(1 for d in args.out.iterdir() if d.is_dir() and d != run_dir and (d / "run.json").is_file())
            entry = ledger_entry(args.target, results, expected, earlier)
            (run_dir / "gate_entry.md").write_text(entry, encoding="utf-8")
            print(f"gate ledger entry: {run_dir / 'gate_entry.md'} (append it to the phase ledger as it is)", file=sys.stderr)

    print(json.dumps(results, ensure_ascii=False, indent=2))
    print(json.dumps(manifest, ensure_ascii=False), file=sys.stderr)
    if args.role == "verifier":  # the gate needs every requested verifier's verdicts (a FAIL verdict is a result)
        return 0 if len(results) == len(models) else 1
    return 0 if results else 1


if __name__ == "__main__":
    raise SystemExit(main())
