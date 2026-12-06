#!/usr/bin/env python3
"""Overclaim check: is each cited sentence worded no more strongly than its evidence allows?

An evidence.md entry may carry
    - **Claim Strength:** speculative | observed | supported | strong
    - **Allowed Wording:** was associated with; suggests        (optional, free text)
(idea from claude-scholar's claim schema). Every manuscript sentence that cites [EVID:id] is graded
by its strongest verb:

    hedged      may, might, could, suggest, hypothesize, possibly ...
    associative was associated with, observed, reported, correlated, found ...
    directional showed, reduced, improved, increased, lowered, was higher/lower ...
    causal      demonstrated, proved, established, confirmed, caused, prevented, is effective ...

and compared with the most permissive strength among the entries it cites:

    speculative -> hedged only
    observed    -> hedged or associative
    supported   -> up to directional
    strong      -> anything

Entries without a recognised Claim Strength are not checked. Advisory by default; exit 1 when any
sentence overclaims (use it as a gate if you want one).

    python scripts/check_claim_strength.py drafts/06_discussion.md --evidence knowledge/evidence.md
"""
from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from check_citations import EVID_RE, parse_evidence_entries, strip_code_fences  # noqa: E402
from check_style import split_sentences  # noqa: E402

LEVELS = ('hedged', 'associative', 'directional', 'causal')
ALLOWED = {'speculative': 0, 'observed': 1, 'supported': 2, 'strong': 3}
_I = re.IGNORECASE
ADJ = r"(?<!\ba )(?<!\ban )(?<!with )(?<!of )(?<!\bthe )"  # "an increased risk", "with reduced pain": adjectives
VERBS = {
    3: re.compile(r"\b(?:demonstrat(?:e|es|ed|ing)|prov(?:e|es|ed|en)\b(?! to be)|establish(?:es|ed)? that|(?:has|have) established"
                  r"|confirm(?:s|ed)?|(?<!\bthe )(?<!\bmain )(?<!\bcommon )caus(?:es|ed)\b(?! of\b)|prevent(?:s|ed)\b|eliminat(?:es|ed)\b|leads? to|led to"
                  r"|is (?:effective|superior|safe and effective)|definitive(?:ly)?|clearly (?:show|shows|showed))", _I),
    2: re.compile(r"\b(?:shows|showed|show that|(?:has|have|had) (?:been )?shown|" + ADJ + r"(?:reduc(?:es|ed)|improv(?:es|ed)|increas(?:es|ed)|decreas(?:es|ed)"
                  r"|lowered|enhanc(?:es|ed))\b|outperform(?:s|ed)?|(?:was|were|is|are) (?:higher|lower|better|worse|"
                  r"greater|shorter|longer))", _I),
    1: re.compile(r"\b(?:associated with|association|observ(?:e|es|ed)|report(?:s|ed)?|correlat(?:e|es|ed|ion)|found|noted"
                  r"|linked to|related to)\b", _I),
}
NOT_A_CLAIM = re.compile(r"\b(?:as )?shown in (?:Table|Fig(?:ure)?|Supplementary)\b[^.;,]*", _I)
HEDGE = re.compile(r"\b(?:may|might|could|possibl[ey]|potential(?:ly)?|suggest(?:s|ed|ing)?|hypothes\w+|appear(?:s|ed)? to"
                   r"|seem(?:s|ed)? to|perhaps)\b", _I)


# A negative finding ("did not show", "failed to demonstrate", "no difference") claims no effect:
# grade it as a report, not as a directional or causal claim.
NEGATED = re.compile(r"\b(?:not|no|failed to|neither|nor|without)\s+(?:\w+\s+){0,2}?(?:demonstrat\w*|prov\w*|show\w*|"
                     r"confirm\w*|establish\w*|reduc\w*|improv\w*|increas\w*|decreas\w*|caus\w*|prevent\w*|"
                     r"lead|led|differ\w*|effect\w*|benefit\w*|associat\w*)\b|\bno (?:significant |statistically significant )?"
                     r"(?:difference|differences|effect|benefit|association)\b", _I)
ASSOCIATION = re.compile(r"\b(?:associated with|association (?:between|with)|correlated with|linked to)\b", _I)


CLAUSE = re.compile(r"[;:]|,\s*(?=(?:but|whereas|while|although|though|yet|and)\b)|\s(?=(?:but|whereas|although)\s)", _I)


def clause_level(clause: str) -> int:
    """0 hedged .. 3 causal: the strongest verb in one clause. A hedge, or an explicit association
    ("was associated with lower rates"), caps the clause at associative."""
    level = next((lvl for lvl in (3, 2, 1) if VERBS[lvl].search(clause)), 0)
    if level > 1 and NEGATED.search(clause):
        rest = NEGATED.sub('', clause)
        null_result = re.search(r"\bno (?:significant |statistically significant )?(?:difference|effect|benefit|association)",
                                clause, _I)
        # the only strong verb is negated, or "showed no difference" reports a null result
        if not VERBS[3].search(rest) and (null_result or not VERBS[2].search(rest)):
            level = 1
    if HEDGE.search(clause) or (ASSOCIATION.search(clause) and level < 3):
        return min(level, 1)
    return level


def sentence_level(sentence: str) -> int:
    """The strongest claim among the sentence's clauses: a hedge in one clause ("X could not be shown to
    cause harm") does not soften a claim in another ("but it prevented fractures")."""
    sentence = NOT_A_CLAIM.sub('', sentence)  # "estimates are shown in Table 2" reports, it does not claim
    return max(clause_level(c) for c in CLAUSE.split(sentence))


def strength_of(entry) -> int | None:
    value = (entry.fields.get('claim_strength') or '').strip().lower().split()[:1]
    return ALLOWED.get(value[0]) if value else None


def cited_sentences(text: str):
    """(line, sentence) for every sentence that cites [EVID:...]. Sentences are split per paragraph, so a
    hard-wrapped sentence is graded whole; the line is where its first citation sits."""
    paragraph: list[tuple[int, str]] = []
    for number, line in enumerate(text.splitlines() + [''], start=1):
        if line.strip() and not line.lstrip().startswith(('#', '|')):
            paragraph.append((number, line.strip()))
            continue
        if line.strip():  # a heading or table row stands alone
            yield from _sentences_of([(number, line.strip())])
        yield from _sentences_of(paragraph)
        paragraph = []


def _sentences_of(lines: list[tuple[int, str]]):
    if not any('[EVID:' in text for _, text in lines):
        return
    joined, starts = '', []
    for number, text in lines:
        starts.append((len(joined), number))
        joined += text + ' '
    cursor = 0
    for sentence in split_sentences(joined):
        at = joined.find(sentence, cursor)
        cursor = max(at, cursor)
        if '[EVID:' not in sentence:
            continue
        cite = at + sentence.index('[EVID:') if at >= 0 else 0
        yield max(n for start, n in starts if start <= cite), sentence


def check(paths: list[Path], evidence: Path) -> list[tuple[Path, int, str]]:
    entries = parse_evidence_entries(evidence.read_text(encoding='utf-8'))
    findings = []
    for path in paths:
        text = strip_code_fences(path.read_text(encoding='utf-8', errors='replace'))
        for number, sentence in cited_sentences(text):
            ids = EVID_RE.findall(sentence)
            strengths = [s for s in (strength_of(entries[i]) for i in ids if i in entries) if s is not None]
            if not strengths:
                continue
            allowed, level = max(strengths), sentence_level(sentence)
            wordings = [w.strip().lower() for i in ids if i in entries
                        for w in re.split(r'[;,]', entries[i].fields.get('allowed_wording', '')) if w.strip()]
            if any(w in sentence.lower() for w in wordings) and level < 3:
                continue  # written with the entry's own allowed wording
            if level > allowed:
                names = {v: k for k, v in ALLOWED.items()}
                wording = '; '.join(entries[i].fields.get('allowed_wording', '') for i in ids if i in entries
                                    and entries[i].fields.get('allowed_wording'))
                findings.append((path, number, (
                    f'{LEVELS[level]} wording for {names[allowed]} evidence ({", ".join(ids)}): '
                    f'"{sentence.strip()[:90]}"' + (f'; allowed wording: {wording}' if wording else ''))))
    return findings


def _main(argv: list[str] | None = None) -> int:
    try:
        sys.stdout.reconfigure(encoding='utf-8')
    except Exception:
        pass
    parser = argparse.ArgumentParser(prog='manuwright claim-strength',
                                     description='Flag cited sentences worded more strongly than their evidence.')
    parser.add_argument('files', nargs='+')
    parser.add_argument('--evidence', default='knowledge/evidence.md')
    args = parser.parse_args(argv)
    # a folder means its manuscript files: plans map claims to sources, they do not make them
    paths = [p for f in args.files for p in (sorted(q for q in Path(f).rglob('*') if q.is_file() and q.suffix.lower() == '.md'
                                                     and not q.name.lower().endswith('_plan.md'))
                                             if Path(f).is_dir() else [Path(f)])]
    findings = check(paths, Path(args.evidence))
    for path, line, message in findings:
        print(f'[OVERCLAIM] {path}:{line} {message}')
    print(f'{len(findings)} overclaim(s).' if findings else 'OK: every cited sentence is within its evidence strength.')
    return 1 if findings else 0


def main(argv: list[str] | None = None) -> int:
    try:
        return _main(argv)
    except FileNotFoundError as exc:  # a mistyped path: a one-line message, not a traceback
        print(f'error: file not found: {exc.filename}', file=sys.stderr)
        return 2
    except ValueError as exc:  # e.g. a duplicate Evidence ID in evidence.md
        print(f'error: {exc}', file=sys.stderr)
        return 2


if __name__ == '__main__':
    raise SystemExit(main())
