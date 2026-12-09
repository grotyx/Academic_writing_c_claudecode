#!/usr/bin/env python3
"""Rule-based manuscript linting for academic medical drafts.

Checks terminology, placeholders, overclaiming, statistics notation, and
section-specific style issues. Uses only the Python standard library.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
TERMINOLOGY_FILE = ROOT / "Style" / "terminology.md"


PLACEHOLDER_PATTERNS = [
    re.compile(r"\[(?:TODO|TBD|CITE|REF|INSERT|XX?|\?)\]", re.IGNORECASE),
    re.compile(r"\[ref\s*\d*\]", re.IGNORECASE),
    re.compile(r"\[AUTHOR\b[^\]\n]*\]", re.IGNORECASE),  # [AUTHOR TO SUPPLY]: only the author can fill it
    re.compile(r"\bAuthor et al\.,?\s*year\b", re.IGNORECASE),
]

OVERCLAIM_TERMS = [
    "dramatic",
    "remarkable",
    "groundbreaking",
    "unprecedented",
    "overwhelming evidence",
    "clearly proves",
    "proved that",
    "definitively",
    "most pronounced advantage",
]

RESULTS_INTERPRETATION_TERMS = [
    "suggests",
    "suggest",
    "indicates",
    "indicate",
    "may explain",
    "might explain",
    "clinically meaningful",
    "clinical implication",
    "because",
]

# A p token is `p`, optionally italicised (`*p*`), and never glued to a preceding
# letter (so "group = 30" is not a p-value). The last, generic pattern fires only
# on an UNformatted plain `p`, so a correct `*p* = 0.023` stays clean. Capital *P* is equally fine
# (Spine, JAMA and others use it): follow the target journal.
STAT_STYLE_PATTERNS = [
    (re.compile(r"(?<![A-Za-z])\*?[Pp]\*?\s*=\s*0\.000\b"), "Use p < 0.001, not p = 0.000."),
    (re.compile(r"(?<![A-Za-z])\*?[Pp]\*?\s*=\s*NS\b", re.IGNORECASE), "Use exact p-values or state not significant in text."),
    (LEADING_ZERO := re.compile(r"(?<![A-Za-z])\*?[pP]\*?\s*(?:<=|>=|[<=>\u2264\u2265])\s*\.\d+"),
     "Use a leading zero for p-values, e.g., p = 0.023."),
    (re.compile(r"(?<![A-Za-z*])p\s*[<=>]"), "Use formatted *p* in final manuscript text."),
]


# AMA-style journals (journal_styles p_leading_zero False) write P = .02: a leading zero is the finding there.
AMA_ZERO = re.compile(r"(?<![A-Za-z])\*?[pP]\*?\s*(?:<=|>=|[<=>\u2264\u2265])\s*0\.\d+")


def paper_journal(path: Path) -> str:
    """The "journal" preset of the paper this file belongs to (nearest project.json), or ''."""
    for folder in Path(path).resolve().parents:
        manifest = folder / "project.json"
        if manifest.is_file():
            try:
                value = json.loads(manifest.read_text(encoding="utf-8")).get("journal") or ""
            except (OSError, ValueError, AttributeError):
                return ""
            return value if isinstance(value, str) else ""
    return ""


def journal_preset(journal: str) -> dict:
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    try:
        import journal_styles
    except ImportError:
        return {}
    return journal_styles.STYLES.get(journal, {})


def p_leading_zero(journal: str) -> bool:
    return journal_preset(journal).get("p_leading_zero", True)


def load_forbidden_terms(path: Path) -> dict[str, str]:
    """Parse Style/terminology.md tables for Forbidden Terms -> Preferred Term."""
    if not path.exists():
        return {}

    forbidden: dict[str, str] = {}
    in_table = False
    headers: list[str] = []
    preferred_idx = forbidden_idx = None

    for raw_line in path.read_text(encoding="utf-8").splitlines():
        line = raw_line.strip()
        if not line.startswith("|"):
            in_table = False
            headers = []
            preferred_idx = forbidden_idx = None
            continue

        cells = [cell.strip() for cell in line.strip("|").split("|")]
        normalized = [re.sub(r"[^a-z]", "", cell.lower()) for cell in cells]

        if "preferredterm" in normalized and "forbiddenterms" in normalized:
            headers = normalized
            preferred_idx = headers.index("preferredterm")
            forbidden_idx = headers.index("forbiddenterms")
            in_table = True
            continue

        if not in_table or set("".join(cells)) <= {"-", ":"}:
            continue

        if preferred_idx is None or forbidden_idx is None:
            continue
        if len(cells) <= max(preferred_idx, forbidden_idx):
            continue

        preferred = cells[preferred_idx].strip()
        forbidden_cell = cells[forbidden_idx].strip()
        if not preferred or not forbidden_cell or forbidden_cell in {"-", "—"}:
            continue

        for term in re.split(r";|,", forbidden_cell):
            term = term.strip()
            if term and term not in {"-", "—"}:
                forbidden[term] = preferred

    return forbidden


def iter_markdown_files(paths: list[Path]) -> list[Path]:
    files: list[Path] = []
    for path in paths:
        if path.is_dir():
            # walking a folder: plans, style specs and pending rule lists are not manuscript text
            files.extend(p for p in sorted(path.rglob("*")) if p.is_file() and p.suffix.lower() == ".md"
                         and not p.name.lower().endswith(("_plan.md", "style_spec.md", "pending_style_rules.md")))
        elif path.is_file() and path.suffix.lower() == ".md":
            files.append(path)
    return files


def is_results_file(path: Path, text: str) -> bool:
    name = path.name.lower()
    return name.startswith("05_") or name == "results.md" or re.search(r"^#\s+Results\b", text, re.I | re.M) is not None


def is_discussion_file(path: Path, text: str) -> bool:
    name = path.name.lower()
    return name.startswith("06_") or name == "discussion.md" or re.search(r"^#\s+Discussion\b", text, re.I | re.M) is not None


def is_abstract_file(path: Path, text: str) -> bool:
    name = path.name.lower()
    return name.startswith("02_") or name == "abstract.md" or re.search(r"^#\s+Abstract\b", text, re.I | re.M) is not None


# `**Keywords:**` (or "Key words:") + optional whitespace up to end-of-line. Captures
# whatever the author put after the colon so we can tell "empty" from "filled".
# The label's own closing `**` (if any) is captured with the colon so it does not
# bleed into the value, and any trailing `**` after the value is also stripped.
KEYWORDS_LINE_RE = re.compile(
    r"(?im)^\s*\*{0,2}\s*key\s?words?\s*:\s*\*{0,2}\s*(.*?)\s*\*{0,2}\s*$"
)


def find_keywords_issues(path: Path, text: str) -> list[tuple[str, Path, int, str]]:
    """Every abstract file must carry a filled Keywords line (required by most journals)."""
    hits = list(KEYWORDS_LINE_RE.finditer(text))
    if not hits:
        return [("KEYWORDS_MISSING", path, 1,
                 "Abstract has no Keywords line. Add '**Keywords:** term1; term2; ...' (3-6 MeSH terms).")]
    issues: list[tuple[str, Path, int, str]] = []
    for match in hits:
        value = match.group(1).strip()
        line_no = text.count("\n", 0, match.start()) + 1
        if not value:
            issues.append(("KEYWORDS_EMPTY", path, line_no,
                           "Empty Keywords line. Fill with 3-6 MeSH terms, semicolon-separated."))
            continue
        # split on ; or , (either separator is common), ignore empties
        terms = [t.strip() for t in re.split(r"[;,]", value) if t.strip()]
        if len(terms) < 3:
            issues.append(("KEYWORDS_TOO_FEW", path, line_no,
                           f"Only {len(terms)} keyword(s); most journals require 3-6."))
        elif len(terms) > 6:
            issues.append(("KEYWORDS_TOO_MANY", path, line_no,
                           f"{len(terms)} keywords; most journals cap at 6."))
    return issues


def line_collections(text: str):
    for idx, line in enumerate(text.splitlines(), start=1):
        yield idx, line


def add_issue(issues: list[tuple[str, Path, int, str]], code: str, path: Path, line: int, message: str) -> None:
    issues.append((code, path, line, message))


def display_path(path: Path) -> Path:
    try:
        return path.resolve().relative_to(ROOT)
    except ValueError:
        return path


def lint_file(path: Path, forbidden_terms: dict[str, str]) -> list[tuple[str, Path, int, str]]:
    text = path.read_text(encoding="utf-8", errors="replace")
    issues: list[tuple[str, Path, int, str]] = []
    results = is_results_file(path, text)
    discussion = is_discussion_file(path, text)

    if is_abstract_file(path, text):
        issues.extend(find_keywords_issues(path, re.sub(r"<!--.*?-->", lambda m: "\n" * m.group(0).count("\n"), text, flags=re.S)))

    journal = paper_journal(path)
    zero = p_leading_zero(journal)
    # Author notes in multi-line HTML comments and code fences are not manuscript text; blank them
    # line-preservingly so the reported line numbers stay right.
    text_for_lines = re.sub(r"<!--.*?-->|```.*?```", lambda m: "\n" * m.group(0).count("\n"), text, flags=re.S)
    for line_no, line in line_collections(text_for_lines):
        stripped = line.strip()
        if not stripped or stripped.startswith("<!--"):
            continue

        for pattern in PLACEHOLDER_PATTERNS:
            if pattern.search(line):
                add_issue(issues, "PLACEHOLDER", path, line_no, "Unresolved placeholder or citation marker found.")

        lower = line.lower()
        for term, preferred in forbidden_terms.items():
            if not term:
                continue
            # a hyphenated compound is its own term: forbidding "MIS" must not flag "MIS-TLIF"
            if re.search(r"(?<![\w-])" + re.escape(term.lower()) + r"(?![\w-])", lower):
                add_issue(issues, "TERMINOLOGY", path, line_no, f'Forbidden term "{term}"; prefer "{preferred}".')

        for term in OVERCLAIM_TERMS:
            if term in lower:
                add_issue(issues, "OVERCLAIM", path, line_no, f'Potential overstatement: "{term}".')

        for pattern, message in STAT_STYLE_PATTERNS:
            if pattern is LEADING_ZERO and not zero:
                continue
            if pattern.search(line):
                add_issue(issues, "STAT_FORMAT", path, line_no, message)
        if not zero and AMA_ZERO.search(line):
            add_issue(issues, "STAT_FORMAT", path, line_no,
                      f"{journal_preset(journal).get('label', journal)} follows AMA style: no zero before the decimal point of a P value "
                      "(P = .02, P < .001).")

        if "—" in line:
            add_issue(issues, "DASH", path, line_no, "Avoid em dash in running manuscript text.")
        if "–" in line and not re.search(r"\d\s*–\s*\d", line):
            add_issue(issues, "DASH", path, line_no, "Avoid en dash as punctuation in running text.")

        if re.search(r"\bcompared to\b", lower):
            add_issue(issues, "STYLE", path, line_no, 'Use "compared with" for comparisons unless journal style differs.')

        if results:
            for term in RESULTS_INTERPRETATION_TERMS:
                if re.search(r"\b" + re.escape(term) + r"\b", lower):
                    add_issue(issues, "RESULTS_INTERPRETATION", path, line_no, f'Results section may contain interpretation: "{term}".')

        if discussion:
            numeric_tokens = re.findall(r"\b\d+(?:\.\d+)?%?\b", line)
            p_values = re.findall(r"\bp\s*[<=>]", lower)
            if len(numeric_tokens) >= 8 or len(p_values) >= 3:
                add_issue(issues, "DISCUSSION_DENSITY", path, line_no, "Discussion may be repeating too many numeric results; consider referring to tables.")

    return issues


def academic_issues(path: Path) -> list[tuple[str, Path, int, str]]:
    """Academic-prose findings (AI register, contractions, long sentences ...) as lint issues."""
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    import academic_style

    section = academic_style.section_of(path)
    if section is None:
        return []  # references, letters and notes are not manuscript prose
    text = path.read_text(encoding="utf-8", errors="replace")
    project = next((p for p in path.resolve().parents if (p / "project.json").is_file()), None)
    limit = academic_style.long_limit_for(section, project)
    return [(f"ACADEMIC_{code}" if severity == "high" else f"ACADEMIC_ADVICE_{code}", path, line, f"[{severity}] {message}")
            for severity, code, line, message in academic_style.prose_issues(text, section, limit)]


def main() -> int:
    parser = argparse.ArgumentParser(description="Lint manuscript markdown files for terminology and style issues.")
    parser.add_argument("paths", nargs="*", default=["drafts"], help="Markdown files or directories to lint. Default: drafts")
    parser.add_argument("--terminology", default=str(TERMINOLOGY_FILE), help="Path to terminology registry")
    parser.add_argument("--quiet", action="store_true", help="Only print summary")
    parser.add_argument("--academic", action="store_true",
                        help="Also report academic-prose findings (scripts/academic_style.py)")
    args = parser.parse_args()

    input_paths = [Path(p) for p in args.paths]
    files = iter_markdown_files(input_paths)
    terminology_path = Path(args.terminology)
    forbidden_terms = load_forbidden_terms(terminology_path)

    all_issues: list[tuple[str, Path, int, str]] = []
    for file_path in files:
        all_issues.extend(lint_file(file_path, forbidden_terms))
        if args.academic:
            all_issues.extend(academic_issues(file_path))

    if not args.quiet:
        for code, path, line, message in all_issues:
            print(f"[{code}] {display_path(path)}:{line} {message}")

    blocking = [i for i in all_issues if not i[0].startswith("ACADEMIC_ADVICE_")]
    advice = len(all_issues) - len(blocking)
    print(f"Checked {len(files)} markdown file(s); found {len(blocking)} issue(s)"
          + (f" and {advice} academic suggestion(s)." if advice else "."))
    return 1 if blocking else 0


if __name__ == "__main__":
    sys.exit(main())
