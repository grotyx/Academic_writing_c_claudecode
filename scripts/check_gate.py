#!/usr/bin/env python3
"""Verify a phase gate ledger before workflow progression.

This script checks the small key/value gate files under review/gates/. It is
the deterministic stop sign between phases: a gate must record `status: PASS`
and every required check must be present and PASS.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import importlib.util
import re
from pathlib import Path
import sys
from typing import NamedTuple

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from harness import paths  # noqa: E402  (one set of path rules for every checker)


ROOT = Path(__file__).resolve().parents[1]
SCRIPTS_DIR = Path(__file__).resolve().parent
FIELD_RE = re.compile(r"^([A-Za-z0-9_-]+):\s*(.*?)\s*$")
CHECK_RE = re.compile(r"^\s{2,}([A-Za-z0-9_-]+):\s*(.*?)\s*$")
# Top-level keys whose indented children form a nested key/value block.
NESTED_BLOCKS = ("checks", "provenance")
# A recorded provenance value must be a full sha256 hex digest (optionally
# prefixed with "sha256:"); anything else is a placeholder/typo, not a hash.
HEX64_RE = re.compile(r"[0-9a-f]{64}")
# Deterministic checks whose recorded ledger status can be re-validated against a
# live re-run of the canonical checker. This binds a self-reported `checks.<key>:
# PASS` to ground truth -- a stale or fabricated PASS for these dimensions is caught.
CROSS_CHECK_LABELS = ("citation", "numbers", "revision_claims")


class GateEntry(NamedTuple):
    fields: dict[str, str]
    checks: dict[str, str]
    provenance: dict[str, str]
    duplicates: tuple[str, ...] = ()  # keys written twice in one block (the later value used to win silently)


class GateIssue(NamedTuple):
    gate: Path
    field: str
    reason: str
    required_action: str


class GateCheckResult(NamedTuple):
    passed: bool
    failures: list[GateIssue]
    entry: GateEntry | None
    verified: tuple[str, ...] = ()
    cross_verified: tuple[str, ...] = ()


def normalize_key(value: str) -> str:
    return value.strip().casefold().replace("-", "_").replace(" ", "_")


def normalize_status(value: str) -> str:
    return value.strip().upper()


def normalize_path(value: str) -> str:
    """Make artifact paths comparable across platforms.

    The documented Windows commands pass `drafts\\05_results.md` while ledgers
    record `drafts/05_results.md`; both must mean the same artifact. Backslashes
    become "/", and "." and ".." segments are folded (harness.paths.key).
    """
    return paths.key(value.strip())  # drafts/sub/../05_results.md is one artifact


def normalize_path_obj(path: Path) -> Path:
    """Path form of normalize_path (so a backslash path resolves on POSIX too)."""
    return Path(normalize_path(str(path)))


def strip_inline_comment(value: str) -> str:
    # Gate fields may carry a trailing "# ..." annotation, e.g.
    # "status: PASS  # PASS | FAIL" or "round: 2  # max 2 attempts".
    # Keep only the value before the comment marker.
    return value.split("#", 1)[0].strip()


# A plan's approval line: `manuwright approve` ticks it and adds who/when to it (or appends one when the plan has none)
APPROVAL_LINE_RE = re.compile(r"^[ \t]*-[ \t]*\[[ \t]*[xX]?[ \t]*\][ \t]*(?:\*\*)?사용자 승인 완료[^\n]*(?:\n|$)", re.M)


def sha256_file(path: Path) -> str:
    """Return the lowercase hex sha256 of a file. A plan's approval line does not count: the Phase 3 gate runs
    before the author approves, and `manuwright approve` ticking and annotating that line must not make that PASS stale."""
    data = path.read_bytes()
    if path.suffix.lower() == ".md":  # an approval appended to a plan without a box only adds blank lines and itself
        try:
            data = APPROVAL_LINE_RE.sub("", data.decode("utf-8")).rstrip().encode("utf-8")
        except UnicodeDecodeError:
            pass
    return hashlib.sha256(data).hexdigest()


def hash_is_current(path: Path, recorded: str) -> bool:
    """The recorded digest still matches: the current one, or the plain file digest older ledgers recorded."""
    recorded = recorded.strip().casefold()
    return recorded in (sha256_file(path), hashlib.sha256(path.read_bytes()).hexdigest())


def _load_sibling(module_name: str):
    """Import a sibling checker (scripts/<name>.py) by path.

    The deterministic checkers are stdlib-only modules in this same directory;
    loading by path avoids any package/sys.path requirement regardless of how
    check_gate is invoked (script vs imported module).
    """
    spec = importlib.util.spec_from_file_location(module_name, SCRIPTS_DIR / f"{module_name}.py")
    if spec is None or spec.loader is None:  # pragma: no cover - defensive
        raise ImportError(f"cannot load checker module {module_name}")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def run_live_check(
    label: str,
    artifact: Path,
    *,
    evidence_path: Path | None = None,
    results_dir: Path | None = None,
    base_dir: Path | None = None,
) -> bool:
    """Re-run the canonical checker for `label` against `artifact`; return its PASS.

    Raises on any failure to run (missing source files, etc.) -- the caller turns
    that into a loud gate FAIL rather than a silent pass.
    """
    base = base_dir or ROOT

    def resolve(value: Path) -> Path:
        return value if value.is_absolute() else base / value

    art = resolve(artifact)
    if label == "citation":
        module = _load_sibling("check_citations")
        ev = resolve(evidence_path) if evidence_path else base / "knowledge" / "evidence.md"
        if not ev.is_file():
            raise FileNotFoundError(f"evidence source not found: {ev}")
        return module.check_citations([art], evidence_path=ev).passed
    if label == "numbers":
        module = _load_sibling("check_numbers")
        manifest = paths.manifest(art)  # the same exemptions and results `manuwright verify` applies
        if manifest is None or manifest.parent != base:
            manifest = base / "project.json"
        config = json.loads(manifest.read_text(encoding="utf-8")) if manifest.is_file() else {}
        rd = resolve(results_dir) if results_dir else paths.confined(base, base / config.get("results", "results"))
        if not rd.is_dir():  # a missing source cannot support a live PASS, even for prose without numbers
            raise FileNotFoundError(f"results directory not found: {rd}")
        exempt = {paths.key(name) for name in (config.get("numeric_exemptions") or {})}
        if paths.key(str(art.relative_to(base) if art.is_relative_to(base) else art)) in exempt:
            return True  # the project exempts this file from number checking, with a reason
        module.select_manifest(base, config.get("numeric_allow", []))
        return module.check_numbers([art], results_dir=rd).passed
    if label == "revision_claims":
        module = _load_sibling("check_revision_claims")
        return module.check_revision_claims(
            art, strict=True, draft_root=module.infer_draft_root(
                paths.absolute(art), default=paths.child(base, "drafts") or base / "drafts")).passed  # Drafts/ too
    raise ValueError(f"unknown cross-check label: {label}")


def parse_gate_entry(text: str) -> GateEntry:
    fields: dict[str, str] = {}
    checks: dict[str, str] = {}
    provenance: dict[str, str] = {}
    duplicates: list[str] = []
    current_block: str | None = None

    for raw_line in text.splitlines():
        raw_line = raw_line.lstrip("\ufeff")
        line = raw_line.rstrip()
        if not line or line.lstrip().startswith("#") or line.lstrip().startswith(">"):
            continue

        top_match = FIELD_RE.match(line)
        if top_match and not raw_line.startswith((" ", "\t")):
            key = normalize_key(top_match.group(1))
            value = strip_inline_comment(top_match.group(2))
            if key in fields:
                duplicates.append(key)
            fields[key] = value
            current_block = key if key in NESTED_BLOCKS else None
            continue

        if current_block:
            nested_match = CHECK_RE.match(line)
            if nested_match:
                nested_key = normalize_key(nested_match.group(1))
                nested_value = strip_inline_comment(nested_match.group(2))
                target = checks if current_block == "checks" else provenance if current_block == "provenance" else None
                if target is not None and nested_key in target:
                    duplicates.append(f"{current_block}.{nested_key}")
                if current_block == "checks":
                    checks[nested_key] = normalize_status(nested_value)
                elif current_block == "provenance":  # keep the raw value (hex digest)
                    provenance[nested_key] = nested_value
                continue

            if raw_line and not raw_line.startswith((" ", "\t")):
                current_block = None

    return GateEntry(fields=fields, checks=checks, provenance=provenance, duplicates=tuple(duplicates))


def split_gate_blocks(text: str) -> list[str]:
    """Split a ledger file into per-artifact blocks.

    A block ends at a `---` separator line, or where the next top-level
    `artifact:` key begins (every block records exactly one artifact). Without
    this a file holding two artifact blocks flattens into one entry: later keys
    overwrite earlier ones and the checks merge, so block 1's `citation: FAIL`
    is masked by block 2's `citation: PASS`.
    """
    def key_of(line: str) -> str | None:
        match = FIELD_RE.match(line.rstrip()) if not line.startswith((" ", "\t")) else None
        return normalize_key(match.group(1)) if match else None

    blocks: list[list[str]] = [[]]
    seen_artifact = False
    leading: set[str] = set()  # keys written before this block's artifact: (phase:), which open the next block too
    for raw_line in text.splitlines():
        line = raw_line.lstrip("\ufeff")
        is_artifact = key_of(line) == "artifact"
        if line.strip() == "---":
            blocks.append([])
            seen_artifact, leading = False, set()
        elif is_artifact and seen_artifact:
            carried: list[str] = []  # 'phase:' right above the next artifact: belongs to that block
            while blocks[-1] and key_of(blocks[-1][-1]) in leading:
                carried.insert(0, blocks[-1].pop())
            blocks.append(carried)
            seen_artifact, leading = False, {key_of(c) for c in carried}
        if not seen_artifact and key_of(line) and not is_artifact:
            leading.add(key_of(line))
        seen_artifact = seen_artifact or is_artifact
        blocks[-1].append(line)
    return ["\n".join(block) for block in blocks]


def parse_gate_entries(text: str) -> list[GateEntry]:
    """Parse every artifact block in a ledger (empty blocks dropped)."""
    entries = [parse_gate_entry(block) for block in split_gate_blocks(text)]
    return [entry for entry in entries if entry.fields or entry.checks or entry.provenance]


def phase_code_from_path(gate_path: Path) -> str:
    stem = gate_path.name
    if stem.endswith(".GATE.md"):
        stem = stem[: -len(".GATE.md")]
    else:
        stem = gate_path.stem
    return normalize_key(stem).upper()


def round_problem(entry: GateEntry, max_round: int = 2) -> str | None:
    """Rule 9 counts fix/re-verify attempts (0 = the first verdict). Past max_round the author decides, and the
    entry records that decision in author_decision: (never written by an agent on its own)."""
    raw = entry.fields.get("round", "")
    if not raw:
        return None
    try:
        number = int(raw)
    except ValueError:
        number = -1
    if number < 0:
        return f"round must be a whole number of 0 or more: {raw}"
    if number > max_round and not entry.fields.get("author_decision", "").strip():
        return f"round {number} exceeds max {max_round} with no author_decision"
    return None


def positive_round(value: str) -> int:
    try:
        number = int(value)
    except ValueError:
        number = 0
    if number < 1:
        raise argparse.ArgumentTypeError(f"must be a whole number of 1 or more (got {value!r})")
    return number


def check_gate(
    gate_path: Path,
    *,
    required_checks: list[str] | None = None,
    artifact: str | None = None,
    max_round: int = 2,
    verify_hashes: list[tuple[str, Path]] | None = None,
    cross_checks: list[tuple[str, Path]] | None = None,
    evidence_path: Path | None = None,
    results_dir: Path | None = None,
    base_dir: Path | None = None,
) -> GateCheckResult:
    failures: list[GateIssue] = []
    if not isinstance(max_round, int) or max_round < 1:
        # 0 used to switch the round limit off silently (`if max_round:`); a limit must be a real limit
        raise ValueError(f"max_round must be a whole number of 1 or more, not {max_round!r}")
    if not gate_path.exists():
        return GateCheckResult(
            False,
            [
                GateIssue(
                    gate_path,
                    "<file>",
                    "gate file not found",
                    "Create the gate ledger file under review/gates/ and rerun phase verification.",
                )
            ],
            None,
        )

    entries = parse_gate_entries(gate_path.read_text(encoding="utf-8"))
    recorded_artifacts = [entry.fields.get("artifact", "") for entry in entries]
    if artifact is not None:
        wanted = normalize_path(artifact)
        matching = [
            entry for entry in entries
            if normalize_path(entry.fields.get("artifact", "")) == wanted
        ]
        if len(matching) > 1:
            return GateCheckResult(
                False,
                [
                    GateIssue(
                        gate_path,
                        "artifact",
                        f"{len(matching)} blocks record artifact {artifact}",
                        "Keep exactly one block per artifact in the gate ledger.",
                    )
                ],
                None,
            )
        # No match: fall through to the single-block path so the mismatch is
        # reported alongside whatever else the (first) block gets wrong.
        entry = matching[0] if matching else (entries[0] if entries else GateEntry({}, {}, {}))
    elif len(entries) > 1:
        return GateCheckResult(
            False,
            [
                GateIssue(
                    gate_path,
                    "artifact",
                    f"gate records {len(entries)} artifact blocks "
                    f"({', '.join(a or '<missing>' for a in recorded_artifacts)}); "
                    "cannot tell which one to verify",
                    "Pass --artifact <path> to select the block to check.",
                )
            ],
            None,
        )
    else:
        entry = entries[0] if entries else GateEntry({}, {}, {})

    duplicate_issues = [GateIssue(gate_path, key, f"{key} is recorded twice in one gate block",
                                  "Keep one value per key; record another review round as its own block.")
                        for key in dict.fromkeys(entry.duplicates)]
    failures.extend(duplicate_issues)
    status = normalize_status(entry.fields.get("status", ""))
    if status != "PASS":
        reason = f"status is {status or 'missing'}"
        failures.append(
            GateIssue(
                gate_path,
                "status",
                reason,
                "Record status: PASS only after all verifier outputs pass.",
            )
        )

    # An overall PASS cannot stand beside a recorded failing check, whichever checks the caller named.
    if status == "PASS":
        for check_key, check_status in sorted(entry.checks.items()):
            if check_status not in ("PASS", "N/A"):
                failures.append(
                    GateIssue(
                        gate_path,
                        f"checks.{check_key}",
                        f"status is PASS but check {check_key} is {check_status or 'blank'}",
                        f"Fix the {check_key} failure and re-verify, or record status: FAIL.",
                    )
                )

    if artifact is not None:
        recorded_artifact = entry.fields.get("artifact", "")
        if normalize_path(recorded_artifact) != normalize_path(artifact):
            found = ", ".join(a or "<missing>" for a in recorded_artifacts) or "<missing>"
            failures.append(
                GateIssue(
                    gate_path,
                    "artifact",
                    f"artifact mismatch: expected {artifact}, found {found}",
                    "Use the gate file for the requested artifact or correct the artifact field.",
                )
            )

    problem = round_problem(entry, max_round)
    if problem:
        failures.append(GateIssue(gate_path, "round", problem,
                                  "round counts fix/re-verify attempts: 0 is the first verdict, then 1, 2. Past the "
                                  "limit, ask the author; only the author's own decision goes in author_decision:."))

    for required_check in required_checks or []:
        check_key = normalize_key(required_check)
        check_status = entry.checks.get(check_key)
        if check_status is None:
            failures.append(
                GateIssue(
                    gate_path,
                    f"checks.{check_key}",
                    f"required check {check_key} is missing",
                    f"Run the {check_key} verifier and record checks: {check_key}: PASS.",
                )
            )
            continue
        if check_status != "PASS":
            failures.append(
                GateIssue(
                    gate_path,
                    f"checks.{check_key}",
                    f"required check {check_key} is {check_status}",
                    f"Fix the {check_key} failure and rerun the verifier before proceeding.",
                )
            )

    # Every artifact hash/live check must refer to the ledger's own artifact.
    # Dependencies use other provenance labels, never an alternate artifact.
    def resolved_path(value):
        path = normalize_path_obj(Path(value))
        return paths.real(path if path.is_absolute() else (base_dir or ROOT) / path)  # a link loop: the path

    # 'drafts/link/../05_results.md' reads as drafts/05_results.md but opens another file: never one key for both
    for value in [entry.fields.get("artifact", ""), entry.fields.get("response", ""),
                  *(str(path) for _, path in list(verify_hashes or []) + list(cross_checks or []))]:
        if value and paths.climbs_link(paths.absolute(value.strip(), base_dir or ROOT)):
            failures.append(GateIssue(gate_path, "artifact", f"'..' after a link in {value} opens another file",
                                      "Write the path plainly, without '..' after a link."))
            return GateCheckResult(False, failures, entry)

    declared = entry.fields.get("artifact", "")
    # revision_claims reads the response letter, not the section: it is bound to the letter the gate recorded
    # (response: <path>, or the --verify-hash response= file), every other check to the declared artifact.
    # A ledger that names the letter only as its artifact: (the form before v1.11.2) binds to that artifact.
    response = entry.fields.get("response", "") or next(
        (str(path) for label, path in verify_hashes or [] if normalize_key(label) == "response"), "") or declared
    bound_paths = [("provenance.artifact", path, declared) for label, path in verify_hashes or []
                   if normalize_key(label) == "artifact"]
    if entry.fields.get("response"):  # the response hash is the hash of the letter the gate names
        bound_paths += [("provenance.response", path, entry.fields["response"]) for label, path in verify_hashes or []
                        if normalize_key(label) == "response"]
    bound_paths += [("cross_check." + label, path, response if normalize_key(label) == "revision_claims" else declared)
                    for label, path in cross_checks or []]
    for field, path, expected in bound_paths:
        if not expected or resolved_path(expected) != resolved_path(path):
            failures.append(GateIssue(gate_path, field,
                f"artifact mismatch: ledger declares {expected or '<missing>'}, checker targets {path}",
                "Use the declared artifact (the response letter for revision_claims) for both freshness and "
                "live verification."))
    # The ledger is text anyone can edit: a path written in it must not make the checker read (and report the
    # hash of) a file outside the paper folder. Paths given on the command line are the caller's own choice.
    paper = Path(base_dir or ROOT).resolve()
    chosen = {resolved_path(path) for _, path in list(verify_hashes or []) + list(cross_checks or [])}
    for label in ("artifact", "response"):
        written = entry.fields.get(label, "")
        if written and resolved_path(written) not in chosen and not resolved_path(written).is_relative_to(paper):
            failures.append(GateIssue(gate_path, label, f"{written} is outside the paper folder {paper}",
                                      "Gate only files inside the paper folder."))
            return GateCheckResult(False, failures, entry)

    # Freshness / provenance: a PASS is only valid for the artifact state it was
    # recorded against. Re-hash each tracked file and compare to the digest the
    # gate stored under `provenance:`. A mismatch means the file changed after the
    # PASS (stale gate) -- the verifiers must run again.
    verified: list[str] = []
    verify_hashes = list(verify_hashes or [])
    # A recorded artifact hash is always checked against the declared artifact, with or without
    # --verify-hash: an edited section must not keep its old PASS just because the flag was left off.
    if "artifact" in entry.provenance and not any(normalize_key(label) == "artifact" for label, _ in verify_hashes):
        if declared:
            verify_hashes.append(("artifact", Path(declared)))  # a blank hash is reported as not recorded below
        else:
            failures.append(GateIssue(gate_path, "artifact", "provenance records an artifact hash but no artifact:",
                                      "Record artifact: <path> for the file the PASS was earned on."))
    # the same for a recorded response hash: an edited letter must not keep its PASS
    if "response" in entry.provenance and not any(normalize_key(label) == "response" for label, _ in verify_hashes):
        if entry.fields.get("response"):
            verify_hashes.append(("response", Path(entry.fields["response"])))
        else:
            failures.append(GateIssue(gate_path, "response", "provenance records a response hash but no response:",
                                      "Record response: <path> for the letter the PASS was earned on."))
    for label, file_path in verify_hashes:
        prov_key = normalize_key(label)
        recorded = entry.provenance.get(prov_key)
        if not recorded:  # missing key or blank value -- nothing to compare against
            failures.append(
                GateIssue(
                    gate_path,
                    f"provenance.{prov_key}",
                    f"freshness hash for {prov_key} is not recorded",
                    f"Record provenance: {prov_key}: <sha256> when the gate passes, then rerun.",
                )
            )
            continue

        resolved = normalize_path_obj(file_path)
        if not resolved.is_absolute():
            resolved = (base_dir or ROOT) / resolved
        if not resolved.is_file():
            failures.append(
                GateIssue(
                    gate_path,
                    f"provenance.{prov_key}",
                    f"cannot verify freshness: {resolved} not found (or not a regular file)",
                    f"Point --verify-hash {prov_key}=<path> at the file that was verified.",
                )
            )
            continue

        recorded_hex = recorded.split(":", 1)[-1].strip().casefold()
        if not HEX64_RE.fullmatch(recorded_hex):
            failures.append(
                GateIssue(
                    gate_path,
                    f"provenance.{prov_key}",
                    f"provenance hash for {prov_key} is not a 64-char sha256: {recorded.strip()[:24]!r}",
                    "Replace the placeholder/typo with a real digest: "
                    "python scripts/check_gate.py --compute-hash <path>.",
                )
            )
            continue

        actual_hex = sha256_file(resolved)
        if not hash_is_current(resolved, recorded_hex):
            failures.append(
                GateIssue(
                    gate_path,
                    f"provenance.{prov_key}",
                    f"stale gate: {prov_key} changed since PASS "
                    f"(recorded {recorded_hex[:12]}, now {actual_hex[:12]})",
                    f"Re-run the verifiers against the current {prov_key} and update the gate.",
                )
            )
        else:
            verified.append(prov_key)

    # Cross-check: re-run the canonical checker for each requested deterministic
    # dimension and assert the ledger's recorded status matches reality. This
    # closes the loophole where a stale or fabricated `checks.<key>: PASS`
    # survives because the gate trusts the ledger without re-validating it.
    cross_verified: list[str] = []
    for label, art_path in cross_checks or []:
        key = normalize_key(label)
        art_path = normalize_path_obj(art_path)
        if key not in CROSS_CHECK_LABELS:
            failures.append(
                GateIssue(
                    gate_path,
                    f"cross_check.{key}",
                    f"unknown cross-check label {key}",
                    f"Use one of: {', '.join(CROSS_CHECK_LABELS)}.",
                )
            )
            continue

        try:
            live_passed = run_live_check(
                key,
                art_path,
                evidence_path=evidence_path,
                results_dir=results_dir,
                base_dir=base_dir,
            )
        except Exception as exc:  # missing sources, unreadable artifact, etc.
            failures.append(
                GateIssue(
                    gate_path,
                    f"cross_check.{key}",
                    f"could not run live {key} check on {art_path}: {exc}",
                    f"Make the {key} source files reachable, then rerun the gate.",
                )
            )
            continue

        recorded = entry.checks.get(key)
        if recorded is None:
            failures.append(
                GateIssue(
                    gate_path,
                    f"cross_check.{key}",
                    f"gate records no {key} check to cross-validate",
                    f"Record checks: {key}: {'PASS' if live_passed else 'FAIL'} to match the live re-check.",
                )
            )
            continue

        ledger_pass = recorded == "PASS"
        if not live_passed:
            # The artifact fails this deterministic check NOW -> the gate must not
            # pass, regardless of what the ledger recorded. A ledger that also
            # records FAIL is honest, but the gate still cannot pass on a broken
            # artifact (otherwise a live failure slips through whenever the check
            # is not also a --require-check).
            if ledger_pass:
                reason = (
                    f"ledger records {key}: PASS but live re-check FAILS "
                    "(stale or fabricated PASS)"
                )
            else:
                reason = (
                    f"live {key} re-check FAILS (ledger records {recorded or 'FAIL'}); "
                    "the gate cannot pass while the artifact fails this check"
                )
            failures.append(
                GateIssue(
                    gate_path,
                    f"cross_check.{key}",
                    reason,
                    f"Fix the {key} failure and re-verify before recording {key}: PASS.",
                )
            )
        elif not ledger_pass:
            failures.append(
                GateIssue(
                    gate_path,
                    f"cross_check.{key}",
                    f"ledger records {key}: {recorded} but live re-check PASSES (stale ledger)",
                    f"Re-verify and update the gate to record {key}: PASS.",
                )
            )
        else:
            cross_verified.append(key)

    return GateCheckResult(
        not failures, failures, entry, tuple(verified), tuple(cross_verified)
    )


def format_result(result: GateCheckResult, gate_path: Path) -> str:
    phase_code = phase_code_from_path(gate_path)
    if result.passed:
        checks = ", ".join(sorted(result.entry.checks)) if result.entry else ""
        recorded = set(result.entry.provenance) if result.entry else set()
        unverified = sorted(recorded - set(result.verified))
        lines = [
            "GATE PASS",
            "verifier: Phase-Gate-Ledger",
            f"gate: {gate_path}",
            f"phase_code: {phase_code}",
            f"status: {result.entry.fields.get('status', '') if result.entry else ''}",
            f"checks: {checks}",
        ]
        # Surface freshness only for gates that use it, so plain gates stay terse.
        if result.verified or recorded:
            verified = ", ".join(sorted(result.verified)) if result.verified else "none"
            lines.append(f"provenance_verified: {verified}")
        if unverified:
            lines.append(
                f"provenance_unverified: {', '.join(unverified)} "
                "(pass --verify-hash to check freshness)"
            )
        if result.cross_verified:
            lines.append(f"cross_checked: {', '.join(sorted(result.cross_verified))}")
        return "\n".join(lines)

    lines = [
        "GATE FAIL",
        f"failure_code: GATE_FAIL {phase_code}",
        "verifier: Phase-Gate-Ledger",
        f"gate: {gate_path}",
        f"failures: {len(result.failures)}",
    ]
    for failure in result.failures:
        lines.extend(
            [
                "---",
                f"field: {failure.field}",
                f"reason: {failure.reason}",
                f"required_action: {failure.required_action}",
            ]
        )
    return "\n".join(lines)


def build_arg_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Verify a review/gates phase ledger file.")
    parser.add_argument(
        "gate",
        type=Path,
        nargs="?",
        help="Gate ledger path, e.g. review/gates/phase_04_draft.GATE.md",
    )
    parser.add_argument(
        "--require-check",
        action="append",
        default=[],
        help="Required check name that must be recorded as PASS. Repeat for multiple checks.",
    )
    parser.add_argument("--artifact", help="Artifact path that must match the gate artifact field.")
    parser.add_argument("--max-round", type=positive_round, default=2,
                        help="Maximum allowed fix/re-verify round (1 or more; default 2, CLAUDE.md Rule 9).")
    parser.add_argument(
        "--verify-hash",
        action="append",
        default=[],
        metavar="LABEL=PATH",
        help="Freshness check: verify sha256(PATH) equals the gate's provenance.<LABEL>. "
        "Repeat per tracked file, e.g. --verify-hash artifact=drafts/05_results.md.",
    )
    parser.add_argument(
        "--cross-check",
        action="append",
        default=[],
        metavar="LABEL=PATH",
        help="Re-run a deterministic checker live and assert the ledger agrees. "
        f"LABEL in {{{', '.join(CROSS_CHECK_LABELS)}}}; PATH is the artifact to re-check, "
        "e.g. --cross-check citation=drafts/05_results.md. Catches a stale/fabricated PASS.",
    )
    parser.add_argument(
        "--evidence",
        type=Path,
        default=None,
        help="evidence.md used by --cross-check citation (default knowledge/evidence.md).",
    )
    parser.add_argument(
        "--results",
        type=Path,
        default=None,
        help="results/ dir used by --cross-check numbers (default results).",
    )
    parser.add_argument(
        "--base-dir",
        type=Path,
        default=ROOT,
        help="Project root that ledger artifact/provenance paths resolve against "
        "(default: this checkout; the installed manuwright CLI passes the current project).",
    )
    parser.add_argument(
        "--compute-hash",
        type=Path,
        metavar="PATH",
        help="Print the sha256 of PATH and exit (use to fill provenance fields).",
    )
    return parser


def parse_verify_hash(items: list[str], parser: argparse.ArgumentParser) -> list[tuple[str, Path]]:
    pairs: list[tuple[str, Path]] = []
    for item in items:
        label, _, path_str = item.partition("=")
        label = label.strip()
        path_str = path_str.strip()
        if not label or not path_str:
            parser.error(f"--verify-hash expects LABEL=PATH, got {item!r}")
        pairs.append((label, Path(path_str)))
    return pairs


def main() -> int:
    parser = build_arg_parser()
    args = parser.parse_args()

    if args.compute_hash is not None:
        if not args.compute_hash.is_file():
            parser.error(f"--compute-hash: {args.compute_hash} is not a readable file")
        print(sha256_file(args.compute_hash))
        return 0

    if args.gate is None:
        parser.error("the following arguments are required: gate (unless --compute-hash is used)")

    verify_hashes = parse_verify_hash(args.verify_hash, parser)
    cross_checks = parse_verify_hash(args.cross_check, parser)
    result = check_gate(
        args.gate,
        required_checks=args.require_check,
        artifact=args.artifact,
        max_round=args.max_round,
        verify_hashes=verify_hashes,
        cross_checks=cross_checks,
        evidence_path=args.evidence,
        results_dir=args.results,
        base_dir=args.base_dir,
    )
    print(format_result(result, args.gate))
    return 0 if result.passed else 1


if __name__ == "__main__":
    raise SystemExit(main())
