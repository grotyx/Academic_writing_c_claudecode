#!/usr/bin/env python3
"""PreToolUse hook: enforce the plan-first gates (CLAUDE.md Rules 7 & 8).

Reads the Claude Code PreToolUse event JSON from stdin and BLOCKS (exit 2) a
Write/Edit/MultiEdit that would:
  - draft a manuscript section (`drafts/.../0N_*.md`) without a `draft_plan.md`
    in the same drafts folder (Rule 8), or
  - create an analysis script (`data/.../py/*.py`) without an `analysis_plan.md`
    in the corresponding data folder (Rule 7).
A plan only counts when it has no unresolved template placeholders AND carries
a checked `- [x] 사용자 승인 완료` line; a plan missing that line is blocked.

Exit-code contract (Claude Code): 0 = allow, 2 = block (stderr is shown to
Claude). Any other failure is treated as a non-blocking error.

Academic writing mode `strict` (`manuwright mode strict`): a write to a manuscript prose file
under drafts/ is also BLOCKED when the new text has high-severity academic-style findings
(AI-register phrases, trailing "-ing" clauses, contractions, bold in running text, chat
residue); see scripts/academic_style.py. In the default `academic` mode those findings are
reported after the edit instead (lint_on_edit.py).

This hook FAILS OPEN: on any parse/logic error it returns 0 (allow). A gate
must never wedge the user's workflow because of a hook bug.
"""

from __future__ import annotations

import json
import os
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from harness import paths  # noqa: E402  (one set of path rules for the hooks, harness and checkers)
from plan_validation import has_checked_approval, validate_plan_content, approval_problem, describe_missing, find_placeholder

# Tools that can create or modify files in Claude Code.
WRITE_TOOLS = ("Write", "Edit", "MultiEdit", "apply_patch")  # apply_patch = Codex

# Manuscript section files: 01_title.md ... 09_figure_legends.md (basename only,
# anchored on a leading slash so e.g. draft_plan.md / table_1.md never match).
SECTION_RE = re.compile(r"/\d+_[^/]*\.md$", re.IGNORECASE)  # 01_title ... 10_appendix, 1_introduction
# Analysis scripts: .../data/py/x.py or .../data/<paper>/py/x.py
# Since v1.10.10 also R scripts, notebooks and scripts directly in data/ or data/<paper>/.
ANALYSIS_SCRIPT_RE = re.compile(r"/data/(?:.+/)?[^/]*\.(?:py|r|rmd|qmd|ipynb)$", re.IGNORECASE)
SCRIPT_FOLDERS = {"py", "r", "scripts", "code"}
# Unnumbered section files (drafts/results.md, drafts/discussion_REV1.md): the section name itself, so
# drafts/table_2_results.md or drafts/discussion_notes.md (Phase 2 tables, notes) are not sections.
UNNUMBERED_SECTION_RE = re.compile(
    r"/(?:main_)?(?:title|abstract|introduction|methods|results|discussion|conclusions?|manuscript)(?:_rev\d+)?\.md$",
    re.IGNORECASE)
# A plan counts as approved only with an explicitly CHECKED approval box (plan_validation.has_checked_approval,
# the one definition harness verify and `manuwright approve` use too). A plan that omits the line altogether is
# not approved (CLAUDE.md Rule 9: an unchecked or missing approval is not a plan).


def _norm(value: str) -> str:
    return (value or "").replace("\\", "/")


def plan_problem(plan: Path, kind: str | None = None) -> str | None:
    """Return why a plan file is not usable as an approved plan, else None."""
    if not plan.exists():
        return "missing"
    try:
        text = plan.read_text(encoding="utf-8")
    except Exception:
        return "unreadable"
    placeholder = find_placeholder(text)  # the same rule `manuwright approve` and harness verify use
    if placeholder:
        line = text.count("\n", 0, placeholder.start()) + 1
        return (f"unresolved template: line {line} still has the placeholder "
                f"\"{placeholder.group(0).strip()[:60]}\"; replace every [...] placeholder with this paper's content")
    if not has_checked_approval(text):  # an approval inside a comment, code fence or inline code does not count
        return ("not approved yet: the author has not ticked `- [x] 사용자 승인 완료` "
                "(or approved it in chat for `manuwright approve`)")
    kind = kind or ("analysis" if plan.name == "analysis_plan.md" else "draft")
    missing = validate_plan_content(text, kind)
    if missing:
        return f"incomplete plan: these items are missing or empty: {describe_missing(missing)}"
    receipt = approval_problem(plan)
    if receipt and receipt.startswith("stale"):
        return ("the plan was edited after it was approved; show the author the change and record a new approval "
                "(`manuwright approve`)")
    return receipt


PATCH_PATH_RE = re.compile(r"^\*\*\* (?:Add File|Update File|Move to): (.+?)\s*$", re.M)


def event_paths(event: dict) -> list[str]:
    """Target paths of a write event: Claude `file_path`, or Codex `apply_patch` headers."""
    if event.get("tool_name") not in WRITE_TOOLS:
        return []
    tool_input = event.get("tool_input") or {}
    if tool_input.get("file_path"):
        return [tool_input["file_path"]]
    return PATCH_PATH_RE.findall(str(tool_input.get("command") or tool_input.get("patch") or ""))


def decide(event: dict) -> str | None:
    """Return a block reason, or None to allow. Pure function for testing."""
    for raw_path in event_paths(event):
        reason = decide_path(event.get("cwd") or ".", raw_path) or strict_style(event, raw_path,
                                                                                 normalized(event.get("cwd") or ".", raw_path))
        if reason:
            return reason
    return None


def is_prose_file(raw_path: str) -> bool:
    """A manuscript section under drafts/ (01_title ... 07_conclusion, incl. revision copies); not references,
    figure legends, response letters, notes or plans."""
    import academic_style

    spath = "/" + _norm(raw_path).lstrip("/").lower()  # Drafts/ and .MD too
    name = spath.rsplit("/", 1)[-1]
    return ("/drafts/" in spath and name.endswith(".md") and "/figures/" not in spath
            and academic_style.section_of(name) is not None and "letter" not in name and "plan" not in name)


def new_text(event: dict, raw_path: str) -> str:
    """The text this write adds: Write content, Edit/MultiEdit replacements, or a patch's + lines."""
    tool_input = event.get("tool_input") or {}
    if tool_input.get("file_path"):
        if "content" in tool_input:
            return str(tool_input.get("content") or "")
        edits = tool_input.get("edits") or [tool_input]
        return "\n\n".join(str(e.get("new_string") or "") for e in edits if isinstance(e, dict))
    patch = str(tool_input.get("command") or tool_input.get("patch") or "")
    added, inside = [], False
    for line in patch.splitlines():
        header = PATCH_PATH_RE.match(line)
        if header or line.startswith("*** "):
            inside = bool(header) and _norm(header.group(1)) == _norm(raw_path)
            continue
        if inside and line.startswith("+"):
            added.append(line[1:])
    return "\n".join(added)


def normalized(event_cwd: str, raw_path: str) -> str:
    """The write target joined with the event cwd and with dot segments resolved (drafts/figures/../05_results.md)."""
    target = Path(_norm(raw_path))
    if not target.is_absolute():
        target = Path(_norm(event_cwd)) / target
    return _norm(os.path.normpath(str(target)))


def strict_style(event: dict, raw_path: str, target: str | None = None) -> str | None:
    """Strict academic writing mode: block new manuscript prose with high-severity findings."""
    target = target or raw_path
    if not is_prose_file(target):
        return None
    import academic_style

    if academic_style.mode() != "strict":
        return None
    section = academic_style.section_of(target)
    issues = [i for i in academic_style.prose_issues(new_text(event, raw_path), section)
              if i[0] == academic_style.HIGH]
    if not issues:
        return None
    shown = "\n".join(f"- line {line} of the new text [{code}] {message}" for _, code, line, message in issues[:12])
    return (
        f"BLOCKED by academic writing mode (strict): {len(issues)} high-severity style finding(s) in the "
        f"text written to {raw_path}:\n{shown}\n"
        f"Rewrite those sentences and write again. Section card: `manuwright style card {section or '<section>'}`. "
        "(`manuwright mode academic` reports these after the edit instead of blocking.)"
    )


def paper_folder(data: Path, target: Path) -> Path:
    """The folder whose analysis_plan.md governs this script: data/<paper>/ in a multi-paper project (a folder named
    paper..., or one with its own plan, drafts/<paper>/ or results/<paper>/), else data/ itself."""
    below = target.relative_to(data).parts
    if len(below) > 1 and below[0].lower() not in SCRIPT_FOLDERS:
        name = below[0]
        if (re.match(r"paper", name, re.I) or (data / name / "analysis_plan.md").exists()
                or (data.parent / "drafts" / name).is_dir() or (data.parent / "results" / name).is_dir()):
            return data / name
    return data


def analysis_plan_for(target: Path) -> Path:
    """The nearest analysis_plan.md from the script's folder up to its paper folder (data/paper1/py/models/x.py may
    use data/paper1/analysis_plan.md, never data/analysis_plan.md, which belongs to another study: Rule 7 asks for a
    plan per paper). None existing: the expected one for the reply."""
    data = next((f for f in target.parents if f.name.lower() == "data"), target.parent)
    paper = paper_folder(data, target) if target.is_relative_to(data) else data
    for folder in target.parents:
        if (folder / "analysis_plan.md").exists():
            return folder / "analysis_plan.md"
        if folder == paper:
            break
    return paper / "analysis_plan.md"


NOT_DRAFT_FOLDERS = {"knowledge", "data", "review", "output", "results", "style", "profile", "docs"}


def in_drafts(target: Path) -> bool:
    """The file sits in the paper's drafts folder, not merely below a folder called drafts (~/drafts/paper/knowledge)."""
    parts = [p.lower() for p in target.parts]
    if "drafts" not in parts:
        return False
    below = parts[len(parts) - 1 - parts[::-1].index("drafts") + 1:-1]
    return not NOT_DRAFT_FOLDERS & set(below)


def in_revision(target: Path) -> bool:
    """A revision copy: a "revision" folder below the paper's drafts/ folder (drafts/revision/REV1/,
    drafts/paper1/revision/REV1/). A folder named revision above the paper does not count."""
    parts = [p.lower() for p in target.parts]
    if "drafts" not in parts:
        return False
    below = parts[len(parts) - 1 - parts[::-1].index("drafts") + 1:-1]
    return "revision" in below


def decide_path(event_cwd: str, raw_path: str) -> str | None:
    """Judge the write where it is asked for and where it really lands (a link to drafts/ or to a script in
    data/paper2/ is judged as that file); either one blocked blocks the write."""
    for target in paths.places(_norm(raw_path), cwd=_norm(event_cwd) or "."):
        reason = decide_target(target)
        if reason:
            return reason
    return None


def decide_target(target: Path) -> str | None:
    # Only the folders below the paper folder count (a paper under ~/data/ or ~/drafts/ is not in data/ or
    # drafts/), in any case. Without a project.json or WORKFLOW.md above, the whole path is read.
    root = paths.paper_root(target.parent)
    below = paths.parts(root, target) if root is not None else None
    spath = "/" + "/".join(below) if below else "/" + _norm(str(target)).lstrip("/").lower()
    target_in = Path(spath)  # for the folder tests below; the plan is found next to the real target

    # Rule 8 — drafting a section requires a completed draft plan.
    # Revisions (Phase 8) revise an existing manuscript and are exempt.
    if in_drafts(target_in) and not in_revision(target_in) and (SECTION_RE.search(spath) or UNNUMBERED_SECTION_RE.search(spath)):
        plan = target.parent / "draft_plan.md"
        problem = plan_problem(plan)
        if problem:
            if problem == "missing":
                detail = f"{plan} does not exist."
            else:
                detail = f"{plan}: {problem}."
            if problem.startswith("the plan was edited"):
                return f"BLOCKED by workflow gate (CLAUDE.md Rule 8): {detail}"
            return (
                "BLOCKED by workflow gate (CLAUDE.md Rule 8): "
                f"{detail}\n"
                "Fill drafts/draft_plan.md first (`manuwright init` created it; the template is "
                "`manuwright guide draft_plan_template`): complete the 10 items, get the author's approval (they tick the box, or approve in chat and you run "
                "`manuwright approve <plan> --kind draft --approved-by <author> --quote <their words>`), then draft sections."
            )

    # Rule 7 — generating an analysis script requires an approved analysis plan.
    if ANALYSIS_SCRIPT_RE.search(spath):
        plan = analysis_plan_for(target)
        problem = plan_problem(plan)
        if problem:
            if problem == "missing":
                detail = f"{plan} does not exist."
            else:
                detail = f"{plan}: {problem}."
            return (
                "BLOCKED by workflow gate (CLAUDE.md Rule 7): "
                f"{detail}\n"
                "Create analysis_plan.md and get the author's approval first (they tick the box, or approve in chat and you "
                "run `manuwright approve <plan> --kind analysis --approved-by <author> --quote <their words>`)."
            )

    return None


def main() -> int:
    try:
        sys.stdout.reconfigure(encoding="utf-8")  # avoid cp949 console crashes
        sys.stderr.reconfigure(encoding="utf-8")
        sys.stdin.reconfigure(encoding="utf-8")  # Claude Code emits UTF-8 JSON; Windows default is cp949
    except Exception:
        pass
    try:
        event = json.loads(sys.stdin.read() or "{}")
        reason = decide(event)
    except Exception as exc:
        # Fail open, but never silently: the gate did not run for this edit.
        sys.stderr.write(f"WARNING: workflow gate hook error, plan-first check skipped: {exc!r}\n")
        return 0
    if reason:
        sys.stderr.write(reason + "\n")
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
