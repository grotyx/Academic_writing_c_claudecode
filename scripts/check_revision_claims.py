#!/usr/bin/env python3
"""Verify reviewer-response change claims against revised manuscript files.

The checker reads machine-readable [CHANGE] blocks from a response letter and
confirms that each referenced revised section exists and contains the expected
terms. When the original section is available, it also fails if the revised
section is unchanged, which catches ghost revisions.
"""

from __future__ import annotations

import argparse
import difflib
import re
from pathlib import Path
import sys
from typing import NamedTuple


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from harness import paths  # noqa: E402  (one set of path rules for every checker)
CHANGE_RE = re.compile(r"\[CHANGE\](.*?)\[/CHANGE\]", flags=re.IGNORECASE | re.DOTALL)
REV_RE = re.compile(r"REV\d+", flags=re.IGNORECASE)
HIDDEN_RE = re.compile(r"<!--.*?(?:-->|\Z)|```.*?(?:```|\Z)|~~~.*?(?:~~~|\Z)", flags=re.DOTALL)


def shown(text: str) -> str:
    """What a reader (and the DOCX build) sees: HTML comments and code fences removed. A change hidden in a
    comment is not a revision, and a [CHANGE] block inside a comment is an example, not a claim."""
    return HIDDEN_RE.sub("", text)


# No sentence ends after "vs.", "Fig.", "e.g.", "i.e.", "Dr.", "No.", "approx." (any case); after "et al." only
# when a capital letter follows ("... Smith et al. Multiple imputation ..." is two sentences).
SENTENCE_END = (r"(?<=[.!?])(?<!\bvs\.)(?<!\bfig\.)(?<!e\.g\.)(?<!i\.e\.)(?<!\bdr\.)(?<!\bno\.)(?<!approx\.)"
                r"(?:(?<!\bal\.)\s+|\s+(?=(?-i:[A-Z])))")


def sentences(text: str) -> list[str]:
    return [s for s in (normalize_for_compare(part)
                        for part in re.split(SENTENCE_END + r"|\n\s*\n|\n(?=\s*[#|>-])", text, flags=re.I)) if s]


def strip_outer_quotes(value: str) -> str:
    text = value.strip().replace("\u201c", '"').replace("\u201d", '"').replace("\u2018", "'").replace("\u2019", "'")
    return text[1:-1].strip() if len(text) >= 2 and text[0] == text[-1] and text[0] in "'\"" else text


def revision_folder(draft_root: Path, number: int) -> Path | None:
    """drafts/revision/REV<n>, found in any case (revision/rev1 on a case-sensitive file system); None when
    there is none. A linked revision or REV<n> folder is an error (ValueError), never silently skipped."""
    return paths.revision_folder(draft_root, number)


def markdown_plain(text: str) -> str:
    """Quoted revised text without quotes or emphasis marks (**All scans were reviewed.**), case kept."""
    return re.sub(r"\*+|`+|(?<!\w)_+|_+(?!\w)", "", strip_outer_quotes(text))


def changed_sentences(original: str, revised: str, deletion: bool = False) -> list[str]:
    """Sentences of the revision in an added or replaced run, by position (a sentence copied from elsewhere in
    the section still counts where it is new). For a claim that text was deleted, the sentences on either side
    of the cut mark the place; they never count as added text for any other claim."""
    a, b = sentences(original), sentences(revised)
    region: list[str] = []
    for tag, _i1, _i2, j1, j2 in difflib.SequenceMatcher(None, a, b, autojunk=False).get_opcodes():
        if tag in ("replace", "insert"):
            region += b[j1:j2]
        elif tag == "delete" and deletion:
            region += b[max(0, j1 - 1):j1 + 1]
    return region


def is_deletion(claim: "ChangeClaim") -> bool:
    """A deletion is declared with `type: deletion` (words in the claim are not enough: "hardware removal")."""
    return claim.fields.get("type", "").strip().lower() in ("deletion", "delete", "deleted")


class ChangeClaim(NamedTuple):
    comment_id: str
    claim: str
    section: str
    expected_terms: list[str]
    revised_text: str
    fields: dict[str, str]


class CheckFailure(NamedTuple):
    comment_id: str
    section: str
    reason: str
    required_action: str


class CheckWarning(NamedTuple):
    comment_id: str
    section: str
    reason: str


class CheckResult(NamedTuple):
    passed: bool
    claims: list[ChangeClaim]
    failures: list[CheckFailure]
    warnings: list[CheckWarning]


def normalize_key(value: str) -> str:
    return value.strip().lower().replace(" ", "_").replace("-", "_")


def split_expected_terms(value: str) -> list[str]:
    clean = value.strip().strip("[]")
    if not clean:
        return []
    separator_pattern = r";"
    if ";" not in clean and "," in clean:
        separator_pattern = r","
    return [term.strip().strip("`\"'") for term in re.split(separator_pattern, clean) if term.strip()]


def clean_revised_text(value: str) -> str:
    clean = value.strip()
    for marker in ("**", "__", "*", "_"):
        if clean.startswith(marker) and clean.endswith(marker) and len(clean) > len(marker) * 2:
            clean = clean[len(marker) : -len(marker)].strip()
    return clean


def is_structural_line(value: str) -> bool:
    return bool(
        re.match(r"^(comment\s+[\w.\-)]+|reviewer\s*#?\d+\s*:?)", value, flags=re.IGNORECASE)
        or re.match(r"^(response|location|reviewer closing)\s*:", value, flags=re.IGNORECASE)
        or value.strip().upper() in {"[CHANGE]", "[/CHANGE]"}
    )


def extract_revised_text(text_after_change: str) -> str:
    lines = text_after_change.splitlines()
    for index, raw_line in enumerate(lines):
        line = raw_line.strip()
        match = re.match(r"^revised text:\s*(.*)$", line, flags=re.IGNORECASE)
        if not match:
            continue

        inline_value = clean_revised_text(match.group(1))
        if inline_value:
            return inline_value

        collected: list[str] = []
        for follow_line in lines[index + 1 :]:
            follow = follow_line.strip()
            if not follow:
                if collected:
                    break
                continue
            if is_structural_line(follow):
                break
            collected.append(follow)
        return clean_revised_text(" ".join(collected))
    return ""


def parse_fields(block_text: str) -> dict[str, str]:
    fields: dict[str, str] = {}
    for raw_line in block_text.splitlines():
        line = raw_line.strip()
        if not line or ":" not in line:
            continue
        key, value = line.split(":", 1)
        fields[normalize_key(key)] = value.strip()
    return fields


def parse_change_blocks(response_text: str) -> list[ChangeClaim]:
    response_text = shown(response_text)
    matches = list(CHANGE_RE.finditer(response_text))
    claims: list[ChangeClaim] = []

    for index, match in enumerate(matches):
        fields = parse_fields(match.group(1))
        next_start = matches[index + 1].start() if index + 1 < len(matches) else len(response_text)
        text_after_change = response_text[match.end() : next_start]
        claims.append(
            ChangeClaim(
                comment_id=fields.get("comment_id", ""),
                claim=fields.get("claim", ""),
                section=fields.get("section", ""),
                expected_terms=split_expected_terms(fields.get("expected_terms", "")),
                revised_text=extract_revised_text(text_after_change),
                fields=fields,
            )
        )
    return claims


def infer_revision_id(response_path: Path) -> str:
    for value in [response_path.parent.name, response_path.stem]:
        match = REV_RE.search(value)
        if match:
            return match.group(0).upper()
    return ""


def in_revision_folder(path: Path) -> bool:
    """path sits directly in a revision/REV<n>/ folder (folders above the paper do not count)."""
    path = paths.lexical(path)
    root = paths.paper_root(path.parent)
    below = paths.parts(root, path) if root is not None else None
    if below is not None:
        return len(below) >= 3 and below[-3] == "revision" and bool(REV_RE.fullmatch(below[-2]))
    return bool(REV_RE.fullmatch(path.parent.name)) and path.parent.parent.name.lower() == "revision"


def infer_draft_root(path: Path, default: Path | None = None) -> Path:
    """The drafts folder a file belongs to: above its revision/REV<n>/ folder, or, for a file in the paper's drafts/
    (drafts/paper2/04_methods_REV1.md), its own folder. Only folders below the paper folder count (a folder named
    revision or drafts above the paper is ignored). Otherwise `default` (the manifest's drafts/), else drafts/ of
    the current folder, never the engine's own template drafts."""
    whole = list(paths.lexical(path).parts)
    lowered = [part.lower() for part in whole]
    root = paths.paper_root(Path(path).parent)
    below = paths.parts(root, path) if root is not None else None
    if below is not None:  # the paper folder is known: only what lies below it counts
        start = len(whole) - len(below)
    else:  # no project.json: the innermost folder named drafts stands for the paper's
        start = max((i for i, part in enumerate(lowered[:-1]) if part == "drafts"), default=1)
    for index in range(len(whole) - 2, start - 1, -1):
        if lowered[index] == "revision" and REV_RE.fullmatch(whole[index + 1]):
            return Path(*whole[:index])
    if start < len(whole) - 1 and lowered[start] == "drafts" and "revision" in lowered[start + 1:-1]:
        return Path(*whole[:lowered.index("revision", start + 1)])  # drafts/paper2/revision/response_REV1.md
    between = set(lowered[start + 1:-1])  # drafts/x.md or drafts/paper2/x.md, not drafts/revision/ or ~/drafts/p/review/
    if (start < len(whole) - 1 and lowered[start] == "drafts" and lowered[-1].endswith(".md")
            and not between & NOT_DRAFT_FOLDERS):
        return Path(*whole[:-1])
    return Path(default) if default is not None else Path.cwd() / "drafts"


NOT_DRAFT_FOLDERS = {"revision", "review", "knowledge", "data", "output", "results", "style", "profile", "docs"}


def find_in(base: Path | None, written: str, paper: Path | None = None) -> Path | None:
    """The file `written` (drafts\\revision\\REV1\\x.md, Drafts/x.MD) below base: '/' and '\\' alike, each name in
    any case; a link on the way is an error (ValueError), as for every other revision file. Never above paper."""
    if base is None:
        return None
    current = Path(base)
    for part in written.replace("\\", "/").split("/"):
        if part in ("", "."):
            continue
        current = current.parent if part == ".." else paths.child(current, part)
        if current is None or (paper is not None and paths.relative(paper, current) is None):
            return None
    return current if current.is_file() else None


def revision_numbers(draft_root: Path) -> list[int]:
    """The n of every revision/REV<n>/ folder in draft_root, in any case, ascending."""
    folder = paths.child(draft_root, "revision")
    return sorted(int(m.group(1)) for f in (folder.iterdir() if folder is not None and folder.is_dir() else ())
                  for m in [re.fullmatch(r"rev(\d+)", f.name, re.IGNORECASE)] if m)


def paper_root(draft_root: Path) -> Path:
    """The paper folder: the folder holding project.json (or WORKFLOW.md) at or above the draft root; without one,
    the parent of the nearest folder named drafts; a draft root that is not inside a drafts folder is the paper."""
    found = paths.paper_root(draft_root)
    if found is not None:
        return paths.real(found)
    root = draft_root.resolve()
    return next((p.parent for p in [root, *root.parents] if p.name.lower() == "drafts"), root)


def dedupe_paths(paths: list[Path]) -> list[Path]:
    seen: set[Path] = set()
    deduped: list[Path] = []
    for path in paths:
        key = path.resolve() if path.exists() else path.absolute()
        if key not in seen:
            seen.add(key)
            deduped.append(path)
    return deduped


def normalize_section_stem(section: str, revision_id: str) -> str:
    stem = Path(paths.key(section)).stem if section else ""  # drafts\\x_REV1.md too
    # any _REVn suffix: a response outside revision/REVn/ (review/response_letter.md) still names 05_results_REV1
    return re.sub(r"_REV\d+$", "", stem, flags=re.IGNORECASE)


def resolve_revised_section_path(claim: ChangeClaim, response_path: Path, draft_root: Path) -> Path | None:
    section = claim.section.strip()
    if not section:
        return None

    revision_id = infer_revision_id(response_path)
    section_path = Path(paths.key(section))
    candidates: list[Path] = []
    paper = paper_root(draft_root)

    if section_path.is_absolute():
        candidates.append(paths.confined(paper, section_path))  # a link or a file outside the paper: an error
    else:
        # the letter's revision; a letter without a number (review/response.md): the newest on disk, as the
        # submission scope check expects
        number = int(revision_id[3:]) if revision_id else max(revision_numbers(draft_root), default=None)
        folder = revision_folder(draft_root, number) if number else None  # any case
        places = (folder, response_path.parent, draft_root, paper)  # the submitted copy before one next to the letter
        if section_path.suffix:
            names = [section]
        else:
            stem = section_path.as_posix()
            names = ([f"{stem}_REV{number}.md"] if number else []) + [f"{stem}.md"]
        # the numbered copy wherever it is first, then the plain name; the first place that has it
        candidates.append(next((found for name in names for place in places
                                for found in [find_in(place, name, paper)] if found is not None), None))
    candidates = [c for c in candidates if c is not None]

    for candidate in dedupe_paths(candidates):
        if candidate.exists() and candidate.resolve().is_relative_to(paper):  # never a file outside the paper
            return candidate
    return None


def resolve_original_section_path(claim: ChangeClaim, response_path: Path, draft_root: Path,
                                  revised_path: Path | None = None) -> Path | None:
    section = claim.section.strip()
    if not section:
        return None

    # a letter outside revision/REVn/ (review/response.md): the revision, and the paper's drafts folder, are
    # those of the revised file (drafts/paper2/revision/REV2/04_methods_REV2.md, or drafts/04_methods_REV2.md)
    revision_id = infer_revision_id(response_path)
    if revised_path is not None and not in_revision_folder(response_path):
        revision_id = revision_id or infer_revision_id(revised_path)  # review/response_letter_REV2.md names it
        draft_root = infer_draft_root(revised_path, default=draft_root)
    base_stem = normalize_section_stem(section, revision_id)
    # Reconstruct the preceding submission overlay: newest earlier revision
    # containing this section, then the initial draft. Never compare REV2 to
    # the initial draft when REV1 already changed the section.
    paper = paper_root(draft_root)
    if revision_id:
        number = int(revision_id[3:])
        for previous in range(number - 1, 0, -1):
            candidate = paths.section_file(revision_folder(draft_root, previous), base_stem, previous)  # any case
            if candidate is not None and candidate.resolve().is_relative_to(paper):  # never outside the paper
                return candidate
    first = paths.section_file(draft_root, base_stem)
    if first is not None and first.resolve().is_relative_to(paper):
        return first
    section_path = Path(paths.key(section))
    candidates: list[Path] = [draft_root / f"{base_stem}.md"]
    if section_path.suffix and not section_path.is_absolute():
        candidates.append(find_in(draft_root, section_path.name) or draft_root / section_path.name)

    for candidate in dedupe_paths(candidates):
        if candidate.exists() and candidate.resolve().is_relative_to(paper):  # never a file outside the paper
            return candidate
    return None


def normalize_for_compare(value: str) -> str:
    text = value.replace("\u201c", '"').replace("\u201d", '"').replace("\u2018", "'").replace("\u2019", "'")
    text = re.sub(r"[*_`]", "", text).strip()
    if len(text) >= 2 and text[0] == text[-1] and text[0] in {"'", '"'}:
        text = text[1:-1].strip()
    return re.sub(r"\s+", " ", text).casefold()


def check_claim(
    claim: ChangeClaim,
    response_path: Path,
    draft_root: Path,
    *,
    strict: bool = False,
) -> tuple[list[CheckFailure], list[CheckWarning]]:
    failures: list[CheckFailure] = []
    warnings: list[CheckWarning] = []

    missing_fields = [
        name
        for name, value in {
            "comment_id": claim.comment_id,
            "section": claim.section,
            "expected_terms": "; ".join(claim.expected_terms),
        }.items()
        if not value
    ]
    if missing_fields:
        failures.append(
            CheckFailure(
                claim.comment_id or "<missing>",
                claim.section or "<missing>",
                f"missing required [CHANGE] field(s): {', '.join(missing_fields)}",
                "Complete comment_id, section, and expected_terms in the [CHANGE] block.",
            )
        )
        return failures, warnings

    try:
        revised_path = resolve_revised_section_path(claim, response_path, draft_root)
    except ValueError as exc:  # outside the paper, or a linked/case-duplicated revision folder: a FAIL, not a crash
        failures.append(CheckFailure(claim.comment_id, claim.section, f"revised section cannot be read: {exc}",
                                     "Point the section field at the paper's own file, not a link."))
        return failures, warnings
    if revised_path is None:
        failures.append(
            CheckFailure(
                claim.comment_id,
                claim.section,
                "revised section file not found",
                "Create the revised section file or correct the section field in the [CHANGE] block.",
            )
        )
        return failures, warnings

    revised_text = shown(revised_path.read_text(encoding="utf-8"))
    revised_norm = normalize_for_compare(revised_text)

    for term in claim.expected_terms:
        if normalize_for_compare(term) not in revised_norm:
            failures.append(
                CheckFailure(
                    claim.comment_id,
                    claim.section,
                    f"missing expected term: {term}",
                    "Revise the manuscript section or update expected_terms to match the actual change.",
                )
            )

    if claim.revised_text and normalize_for_compare(claim.revised_text) not in revised_norm:
        failures.append(
            CheckFailure(
                claim.comment_id,
                claim.section,
                "revised text quoted in response was not found in revised section",
                "Copy the final manuscript wording into Revised text or update the manuscript to match it.",
            )
        )

    original_path = resolve_original_section_path(claim, response_path, draft_root, revised_path)
    if original_path is None:
        warning = CheckWarning(claim.comment_id, claim.section, "original section file not found; diff unchanged check skipped")
        if strict:
            failures.append(
                CheckFailure(
                    claim.comment_id,
                    claim.section,
                    warning.reason,
                    "Provide the original section file under the draft root or rerun without --strict.",
                )
            )
        else:
            warnings.append(warning)
    else:
        original_text = shown(original_path.read_text(encoding="utf-8"))
        if normalize_for_compare(original_text) == revised_norm:
            failures.append(
                CheckFailure(
                    claim.comment_id,
                    claim.section,
                    "section unchanged from original",
                    "Apply the claimed manuscript revision or remove the change claim from the response.",
                )
            )
        else:
            # The claimed change must be in what changed: a sentence that was already there does not prove a
            # revision just because another sentence of the section changed.
            changed = " ".join(changed_sentences(original_text, revised_text, is_deletion(claim)))
            # a quoted quote ("We added X. Results held.") loses its outer quotes before it is split
            quote = sentences(markdown_plain(claim.revised_text)) if claim.revised_text else []
            if quote and not any(x in changed or (changed and changed in x) for x in quote):
                failures.append(
                    CheckFailure(
                        claim.comment_id,
                        claim.section,
                        "revised text quoted in response was already in the original section",
                        "Quote the sentence that was actually added or changed, or mark the response as pointing "
                        "to existing text instead of a change.",
                    )
                )
            elif not quote and any(normalize_for_compare(t) not in changed for t in claim.expected_terms):
                failures.append(
                    CheckFailure(
                        claim.comment_id,
                        claim.section,
                        "an expected term is not in the changed text (it was already in the original): "
                        + "; ".join(t for t in claim.expected_terms if normalize_for_compare(t) not in changed),
                        "List terms from the sentences that were actually added or changed, or quote the "
                        "changed sentence in Revised text.",
                    )
                )

    return failures, warnings


def check_revision_claims(
    response_path: Path,
    *,
    draft_root: Path | None = None,
    strict: bool = False,
    allow_no_changes: bool = False,
) -> CheckResult:
    response_path = paths.absolute(response_path)  # links on the way stay visible to the folder checks
    root = paths.absolute(draft_root) if draft_root else infer_draft_root(response_path)
    response_text = response_path.read_text(encoding="utf-8")
    claims = parse_change_blocks(response_text)
    failures: list[CheckFailure] = []
    warnings: list[CheckWarning] = []

    if not claims and not allow_no_changes:
        failures.append(
            CheckFailure(
                "<none>",
                "<none>",
                "no [CHANGE] blocks found",
                "Add [CHANGE] blocks for manuscript changes or rerun with --allow-no-changes.",
            )
        )
        return CheckResult(False, claims, failures, warnings)

    for claim in claims:
        claim_failures, claim_warnings = check_claim(claim, response_path, root, strict=strict)
        failures.extend(claim_failures)
        warnings.extend(claim_warnings)

    return CheckResult(not failures, claims, failures, warnings)


def format_result(result: CheckResult, response_path: Path) -> str:
    lines: list[str] = []
    if result.passed:
        lines.extend(
            [
                "GATE PASS",
                "verifier: Ghost-Revision",
                f"artifact: {response_path}",
                f"checked: {len(result.claims)} change claim(s), 0 failures",
            ]
        )
        if result.warnings:
            lines.append(f"warnings: {len(result.warnings)}")
            for warning in result.warnings:
                lines.extend(
                    [
                        f"comment_id: {warning.comment_id}",
                        f"section: {warning.section}",
                        f"warning: {warning.reason}",
                    ]
                )
        return "\n".join(lines)

    lines.extend(
        [
            "GATE FAIL",
            "failure_code: GATE_FAIL REVISION_CLAIMS",
            "verifier: Ghost-Revision",
            f"artifact: {response_path}",
            f"checked: {len(result.claims)} change claim(s), {len(result.failures)} failure(s)",
        ]
    )
    for failure in result.failures:
        lines.extend(
            [
                "---",
                f"comment_id: {failure.comment_id}",
                f"section: {failure.section}",
                f"reason: {failure.reason}",
                f"required_action: {failure.required_action}",
            ]
        )
    return "\n".join(lines)


def build_arg_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Verify response-letter [CHANGE] claims against revised manuscript files.")
    parser.add_argument("response", nargs="?", type=Path, help="Path to response_letter_REV*.md")
    parser.add_argument("--response", dest="response_option", type=Path, help="Path to response_letter_REV*.md")
    parser.add_argument("--draft-root", type=Path, help="Draft root that contains original sections and revision/REV*/")
    parser.add_argument("--strict", action="store_true", help="Fail if the original section is unavailable for diff checks.")
    parser.add_argument(
        "--allow-no-changes",
        action="store_true",
        help="Pass when no [CHANGE] blocks are present.",
    )
    return parser


def main() -> int:
    parser = build_arg_parser()
    args = parser.parse_args()
    response_path = args.response_option or args.response
    if response_path is None:
        parser.error("response path is required")
    if not response_path.exists():
        parser.error(f"Response file not found: {response_path}")

    result = check_revision_claims(
        response_path,
        draft_root=args.draft_root,
        strict=args.strict,
        allow_no_changes=args.allow_no_changes,
    )
    print(format_result(result, response_path))
    return 0 if result.passed else 1


if __name__ == "__main__":
    raise SystemExit(main())
