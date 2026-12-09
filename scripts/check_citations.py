#!/usr/bin/env python3
"""Verify draft [EVID:id] citations against knowledge/evidence.md.

This is the deterministic first gate for citation grounding. It does not judge
whether a cited paper semantically supports a sentence. It blocks references
that are absent from the evidence registry or explicitly marked as unverified
(`Source Status: todo`).
"""

from __future__ import annotations

import argparse
import sys
import re
from pathlib import Path
from typing import NamedTuple


ROOT = Path(__file__).resolve().parents[1]
EVID_RE = re.compile(r"\[EVID:([A-Za-z0-9_.-]+)\]")
# Loose form: anything that looks like an EVID tag. Tags that match this but
# not EVID_RE (e.g. "[EVID:o'brien_2021]", "[EVID:müller_2020]",
# "[EVID:Kim 2020]") are malformed and must fail rather than vanish from the
# gate as "0 tokens".
# Also any opener in another case or spacing ("[evid:x]", "[EVID :x]") and one never closed on its line
# ("[EVID:x." or a tag broken across a line break): these reached the build as literal text.
LOOSE_EVID_RE = re.compile(r"\[\s*EVID\s*:([^\]\n]*)\]?|(?<![\[\w])\(?\s*EVID\s*:\s*([^\s\])]*)\)?", flags=re.IGNORECASE)
HEADING_RE = re.compile(r"^###\s+(.+?)\s*$", flags=re.MULTILINE)
FIELD_RE = re.compile(r"^-\s+\*\*(.+?):\*\*\s*(.*)$")
FENCE_RE = re.compile(r"```.*?```", flags=re.DOTALL)
ALLOWED_SOURCE_STATUSES = frozenset({"verified", "full-text-reviewed", "abstract-only"})

INLINE_CODE_RE = re.compile(r"`[^`\n]+`")


class EvidenceEntry(NamedTuple):
    evidence_id: str
    heading: str
    source_status: str
    fields: dict[str, str]


class CitationIssue(NamedTuple):
    artifact: Path
    citation_id: str
    line: int
    reason: str
    required_action: str


class CitationCheckResult(NamedTuple):
    passed: bool
    checked_tokens: int
    failures: list[CitationIssue]
    warnings: list[CitationIssue]


def normalize_key(value: str) -> str:
    return value.strip().casefold().replace(" ", "_").replace("-", "_")


def normalize_status(value: str) -> str:
    return value.strip().casefold()


HTML_COMMENT_RE = re.compile(r"<!--.*?-->", flags=re.DOTALL)


def strip_code_fences(text: str) -> str:
    # Blank fences, HTML comments and inline code length-preservingly so reported line numbers after them stay
    # correct. A tag in a comment ("<!-- removed [EVID:a] -->") is not a citation: the build drops comments, so
    # numbering it gave the printed references a ghost entry and shifted every number after it.
    text = FENCE_RE.sub(lambda match: "\n" * match.group().count("\n"), text)
    text = HTML_COMMENT_RE.sub(lambda match: "\n" * match.group().count("\n"), text)
    return INLINE_CODE_RE.sub(lambda match: " " * len(match.group()), text)


def slugify_id(value: str) -> str:
    slug = re.sub(r"[^A-Za-z0-9]+", "_", value.strip().lower())
    return re.sub(r"_+", "_", slug).strip("_")


def parse_fields(block: str) -> dict[str, str]:
    fields: dict[str, str] = {}
    for raw_line in block.splitlines():
        match = FIELD_RE.match(raw_line.strip())
        if not match:
            continue
        fields[normalize_key(match.group(1))] = match.group(2).strip()
    return fields


def derive_id_from_heading_or_citation(heading: str, fields: dict[str, str]) -> str:
    evid_match = re.search(r"\[EVID:([A-Za-z0-9_.-]+)\]", heading)
    if evid_match:
        return evid_match.group(1)

    bracket_match = re.match(r"\[([^\]]+)\]", heading.strip())
    if bracket_match and not bracket_match.group(1).isdigit():
        return slugify_id(bracket_match.group(1))

    candidate = heading
    citation = fields.get("citation", "")
    if citation:
        candidate = citation

    author_match = re.search(r"([A-Z][A-Za-z'-]+)", candidate)
    year_match = re.search(r"(19|20)\d{2}", candidate)
    if author_match and year_match:
        return f"{author_match.group(1).lower()}_{year_match.group(0)}"
    return ""


def parse_evidence_entries(evidence_text: str) -> dict[str, EvidenceEntry]:
    # A commented-out entry (the starter example in a new paper) is not registered evidence.
    evidence_text = re.sub(r"<!--.*?-->", "", evidence_text, flags=re.S)
    matches = list(HEADING_RE.finditer(evidence_text))
    entries: dict[str, EvidenceEntry] = {}

    for index, match in enumerate(matches):
        heading = match.group(1).strip()
        start = match.end()
        end = matches[index + 1].start() if index + 1 < len(matches) else len(evidence_text)
        block = evidence_text[start:end]
        fields = parse_fields(block)
        evidence_id = (
            fields.get("evidence_id")
            or fields.get("id")
            or fields.get("evid")
            or derive_id_from_heading_or_citation(heading, fields)
        )
        if not evidence_id:
            continue
        if evidence_id in entries:
            raise ValueError(f"duplicate Evidence ID: {evidence_id}; disambiguate before citing")
        entries[evidence_id] = EvidenceEntry(
            evidence_id=evidence_id,
            heading=heading,
            source_status=normalize_status(fields.get("source_status", "")),
            fields=fields,
        )
    return entries


def iter_evid_tokens(artifact: Path) -> list[tuple[str, int]]:
    text = strip_code_fences(artifact.read_text(encoding="utf-8"))
    tokens: list[tuple[str, int]] = []
    for line_number, line in enumerate(text.splitlines(), start=1):
        for match in EVID_RE.finditer(line):
            tokens.append((match.group(1), line_number))
    return tokens


def iter_malformed_evid_tags(artifact: Path) -> list[tuple[str, int]]:
    """Return (raw_id, line) for EVID-like tags that do not match EVID_RE."""
    text = strip_code_fences(artifact.read_text(encoding="utf-8"))
    malformed: list[tuple[str, int]] = []
    for line_number, line in enumerate(text.splitlines(), start=1):
        for match in LOOSE_EVID_RE.finditer(line):
            if not EVID_RE.match(line, match.start()):
                malformed.append((match.group(1) if match.group(1) is not None else match.group(2) or "", line_number))
    return malformed


def check_citations(
    artifacts: list[Path],
    *,
    evidence_path: Path | None = None,
    require_citations: bool = False,
    fail_abstract_only: bool = False,
) -> CitationCheckResult:
    registry_path = evidence_path or ROOT / "knowledge" / "evidence.md"
    try:
        evidence_entries = parse_evidence_entries(registry_path.read_text(encoding="utf-8"))
    except (OSError, ValueError) as exc:
        issue = CitationIssue(registry_path, "<registry>", 0, str(exc),
                              "Repair the evidence registry and rerun verification.")
        return CitationCheckResult(False, 0, [issue], [])
    failures: list[CitationIssue] = []
    warnings: list[CitationIssue] = []
    checked_tokens = 0

    for artifact in artifacts:
        if not artifact.exists():
            failures.append(
                CitationIssue(
                    artifact,
                    "<file>",
                    0,
                    "artifact file not found",
                    "Correct the artifact path and rerun citation verification.",
                )
            )
            continue

        tokens = iter_evid_tokens(artifact)
        malformed = iter_malformed_evid_tags(artifact)
        checked_tokens += len(tokens) + len(malformed)
        for raw_id, line_number in malformed:
            failures.append(
                CitationIssue(
                    artifact,
                    raw_id,
                    line_number,
                    "malformed citation id (allowed: A-Z a-z 0-9 _ . -)",
                    "Rewrite the tag as [EVID:author_year] using only ASCII letters, digits, '_', '.', '-'.",
                )
            )
        if require_citations and not tokens:
            failures.append(
                CitationIssue(
                    artifact,
                    "<none>",
                    0,
                    "no [EVID:id] citations found",
                    "Add evidence-grounded citation tags or rerun without --require-citations.",
                )
            )

        for citation_id, line_number in tokens:
            entry = evidence_entries.get(citation_id)
            if entry is None:
                failures.append(
                    CitationIssue(
                        artifact,
                        citation_id,
                        line_number,
                        "citation id not found in knowledge/evidence.md",
                        "Register the source in evidence.md or replace the citation id.",
                    )
                )
                continue

            if not entry.source_status:
                failures.append(
                    CitationIssue(
                        artifact,
                        citation_id,
                        line_number,
                        "missing Source Status in evidence entry",
                        "Add Source Status: verified | abstract-only | full-text-reviewed | todo.",
                    )
                )
                continue

            if entry.source_status == "todo":
                failures.append(
                    CitationIssue(
                        artifact,
                        citation_id,
                        line_number,
                        "Source Status is todo",
                        "Verify the source and update Source Status before citing it.",
                    )
                )
                continue

            if entry.source_status not in ALLOWED_SOURCE_STATUSES:
                failures.append(CitationIssue(
                    artifact, citation_id, line_number,
                    f"unrecognized or disallowed Source Status: {entry.source_status}",
                    "Verify the source and use an explicitly supported status."))
                continue

            if entry.source_status == "abstract-only":
                issue = CitationIssue(
                    artifact,
                    citation_id,
                    line_number,
                    "Source Status is abstract-only",
                    "Use only claims supported by the abstract or verify the full text.",
                )
                if fail_abstract_only:
                    failures.append(issue)
                else:
                    warnings.append(issue)

    return CitationCheckResult(not failures, checked_tokens, failures, warnings)


def format_result(result: CitationCheckResult, artifacts: list[Path], evidence_path: Path) -> str:
    if result.passed:
        lines = [
            "GATE PASS",
            "verifier: Citation-Grounding",
            f"evidence: {evidence_path}",
            f"artifacts: {len(artifacts)}",
            f"checked: {result.checked_tokens} citation token(s), 0 failures",
        ]
        if result.warnings:
            lines.append(f"warnings: {len(result.warnings)}")
            for warning in result.warnings:
                lines.extend(
                    [
                        "---",
                        f"artifact: {warning.artifact}",
                        f"line: {warning.line}",
                        f"citation: EVID:{warning.citation_id}",
                        f"warning: {warning.reason}",
                        f"required_action: {warning.required_action}",
                    ]
                )
        return "\n".join(lines)

    lines = [
        "GATE FAIL",
        "failure_code: GATE_FAIL CITATIONS",
        "verifier: Citation-Grounding",
        f"evidence: {evidence_path}",
        f"artifacts: {len(artifacts)}",
        f"checked: {result.checked_tokens} citation token(s), {len(result.failures)} failure(s)",
    ]
    for failure in result.failures:
        lines.extend(
            [
                "---",
                f"artifact: {failure.artifact}",
                f"line: {failure.line}",
                f"citation: EVID:{failure.citation_id}",
                f"reason: {failure.reason}",
                f"required_action: {failure.required_action}",
            ]
        )
    return "\n".join(lines)


def build_arg_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Verify [EVID:id] citations against knowledge/evidence.md.")
    parser.add_argument("artifacts", nargs="*", type=Path, help="Markdown files to check")
    parser.add_argument("--section", action="append", type=Path, default=[], help="Markdown file to check")
    parser.add_argument("--evidence", type=Path, default=ROOT / "knowledge" / "evidence.md", help="Evidence registry path")
    parser.add_argument("--require-citations", action="store_true", help="Fail artifacts that contain no [EVID:id] tags.")
    parser.add_argument("--fail-abstract-only", action="store_true", help="Fail abstract-only sources instead of warning.")
    return parser


def section_files(items: list[Path]) -> list[Path]:
    """A folder means its numbered sections in manuscript order (one rule for every checker: harness.paths)."""
    root = str(Path(__file__).resolve().parents[1])
    if root not in sys.path:
        sys.path.insert(0, root)
    from harness.paths import section_files as expand
    return expand(items)


def main() -> int:
    parser = build_arg_parser()
    args = parser.parse_args()
    try:
        artifacts = section_files([*args.artifacts, *args.section])
    except ValueError as exc:
        parser.error(str(exc))
    if not artifacts:
        parser.error("at least one artifact path is required")
    if not args.evidence.exists():
        parser.error(f"Evidence registry not found: {args.evidence}")

    result = check_citations(
        artifacts,
        evidence_path=args.evidence,
        require_citations=args.require_citations,
        fail_abstract_only=args.fail_abstract_only,
    )
    print(format_result(result, artifacts, args.evidence))
    return 0 if result.passed else 1


if __name__ == "__main__":
    raise SystemExit(main())
