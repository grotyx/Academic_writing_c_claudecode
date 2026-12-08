#!/usr/bin/env python3
"""Letter-blind re-review for a revision: judge the manuscript change before the authors' framing.

A reviewer (human or verifier agent) who reads the response letter together with the diff is pulled
toward the authors' account. This splits the Response-alignment check into three recorded phases
(idea from academic-research-skills' re-review protocol; reimplemented, no text copied):

  Phase 1  expectation   for each reviewer comment, before seeing the revision: what "fully
                         addressed" would look like in the manuscript.
  Phase 2A blind verdict  the original and revised sections and their diff, WITHOUT the response
                         letter: FULLY | PARTIALLY | NOT_ADDRESSED | MADE_WORSE | CANNOT_VERIFY,
                         each with an anchor (file and quoted text) in the revised manuscript.
  Phase 2B final verdict  the letter is revealed. A final verdict that differs from the blind one
                         needs a basis: author_pointer (the letter pointed to evidence the blind
                         read missed), valid_rebuttal, or scope_correction.
  New issues are tagged regression (introduced by the revision) or previously_missed (cannot change
  the decision: no moving goalposts).

  packet  --comments review/reviewer_comments_REV1.md --original drafts --revised drafts/revision/REV1
          --out review/blind_REV1
      writes the blind packet (comments, original and revised sections, diffs, no response letter)
      and a verdict record template with one block per comment.
  check   review/blind_REV1/verdicts.md
      validates the record: every comment has an expectation, a blind verdict with an anchor, a
      final verdict, a basis for every changed verdict, and tagged new issues. Exit 0 = PASS (no
      final NOT_ADDRESSED, MADE_WORSE or CANNOT_VERIFY), else 1. Record response_alignment PASS in the
      phase 8 gate only after this passes.
"""
from __future__ import annotations

import argparse
import difflib
import fnmatch
import hashlib
import json
import os
import re
import shutil
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent))
from harness import paths as pathrules  # noqa: E402  (one set of path rules for every checker)
from check_response_coverage import parse_original_comments  # noqa: E402

VERDICTS = ('FULLY', 'PARTIALLY', 'NOT_ADDRESSED', 'MADE_WORSE', 'CANNOT_VERIFY')
PASSING = ('FULLY', 'PARTIALLY')
BASES = ('author_pointer', 'valid_rebuttal', 'scope_correction')
# A response letter by name ("response_letter", "08_reply_to_reviewers", "author_response"; not "06_dose_response")
LETTER = re.compile(r'^(?:\d+_)?(?:author_?)?(?:response|rebuttal|reply|answers?|cover_?letter|letter)'
                    r'|(?:reply|response|answers?)_?to_?(?:the_?)?(?:reviewer|referee|comment|editor)', re.IGNORECASE)
# ... or by content: reviewer comments answered point by point
REPLIES = re.compile(r'^\W*(?:\*\*)?(?:response|reply|answer|author\'?s? response)(?:\*\*)?\s*(?:to (?:reviewer|comment)[^:]*)?[:\uff1a]',
                     re.IGNORECASE | re.MULTILINE)


def is_letter(path: Path) -> bool:
    if LETTER.search(path.name):
        return True
    text = path.read_text(encoding='utf-8', errors='replace')
    return bool(re.search(r'\breviewer\b', text, re.IGNORECASE)) and len(REPLIES.findall(text)) >= 2


def digests(out: Path) -> dict:
    """Hash of every packet file. A link anywhere in the packet is an error: it could show the blind phase files
    from outside the packet (the response letter) that no check below would see."""
    linked = [p for p in out.rglob('*') if pathrules.is_link(p)]
    if linked:
        raise ValueError(f'the packet holds a link ({linked[0].relative_to(out).as_posix()}); rebuild the packet')
    return {str(p.relative_to(out)).replace('\\', '/'): hashlib.sha256(p.read_bytes()).hexdigest()
            for p in sorted(out.rglob('*')) if p.is_file() and p.name not in ('verdicts.md', 'packet.json')}
BLOCK = re.compile(r'^##\s+(R\d+-C\d+)\s*$', re.MULTILINE)
FIELD = re.compile(r'^([a-z_]+):[ \t]*(.*)$', re.MULTILINE)


def section_key(path: Path) -> str:
    """05_results_REV1.md and 05_results.md -> 05_results."""
    return re.sub(r'_REV\d+$', '', path.stem, flags=re.IGNORECASE).lower()  # Methods_REV2.MD pairs with methods.md


def comment_ids(comments: Path) -> list[str]:
    return [f'R{r}-C{c}' for r, c in sorted(parse_original_comments(comments.read_text(encoding='utf-8')))]


# sections (numbered, 10_appendix too, or by name), revised tables and supplements
SECTION_GLOBS = ('[0-9]*_*.md', 'table_*.md', 'supp*.md', 'title*.md', 'abstract*.md', 'introduction*.md',
                 'methods*.md', 'results*.md', 'discussion*.md', 'conclusion*.md', 'main_*.md', 'manuscript*.md')


def manuscript_files(folder: Path) -> list[Path]:
    """Regular files of the folder named like a section, in any case (Manuscript_REV1.md); a link is never
    followed (it could copy a file from outside the paper)."""
    if not folder.is_dir() or folder.is_symlink():
        return []
    return sorted(p for p in folder.iterdir()
                  if any(fnmatch.fnmatch(p.name.lower(), pattern) for pattern in SECTION_GLOBS)
                  and p.is_file() and not p.is_symlink())


def packet(comments: Path, original: Path, revised: Path, out: Path) -> dict:
    # No link on the way to any input or to the packet folder below the paper folder (project.json or WORKFLOW.md
    # above them; without one, the folder they all share): a linked folder would copy files from outside the
    # paper, or clear and write folders wherever the link points. /tmp and /private/tmp spellings are one folder.
    given = [pathrules.absolute(x) for x in (comments, original, revised, out)]  # '..' after a link kept
    anchor = next((r for r in map(pathrules.paper_root, given) if r is not None), None)
    if anchor is None:
        shared = Path(os.path.commonpath([pathrules.lexical(x) for x in given]))
        if shared.is_symlink():
            raise ValueError(f'{shared} is a link; run it on the folders themselves')
        anchor = Path(os.path.commonpath([pathrules.real(x) for x in given]))
    for path in given:
        if pathrules.linked(anchor, path):
            raise ValueError(f'{path} is or passes through a link, or lies outside {anchor}; give the folder itself')
    original, revised, out = Path(original).resolve(), Path(revised).resolve(), Path(out).resolve()  # "--revised ."
    comments = Path(comments).resolve()
    for source in (original, revised, comments):  # the packet folders are rebuilt: never inside an input
        if source.is_relative_to(out):
            raise ValueError(f'the packet folder {out} overlaps the input {source}; write the packet elsewhere')
    ids = comment_ids(comments)
    if not ids:
        raise ValueError(f'no reviewer comments found in {comments}. Write them as "Reviewer #1:" followed by '
                         '"Comment 1) ...", "Comment 2) ..." (docs/revision_guide.md), then build the packet again.')
    if not [p for p in manuscript_files(revised) if not is_letter(p)]:
        raise ValueError(f'no revised sections found in {revised} (expected files such as 05_results_REV1.md, '
                         'results_REV1.md, table_2_REV1.md); nothing to review')
    out.mkdir(parents=True, exist_ok=True)
    for name in ('verdicts.md', 'packet.json', 'reviewer_comments.md', 'revised', 'original', 'diffs'):
        if (out / name).is_symlink():  # writing it would write wherever the link points
            raise ValueError(f'{out / name} is a link; remove it and build the packet again')
    # Every input is read before anything is cleared: an error leaves the earlier packet as it was.
    # an earlier response letter is never a baseline section (the blind phase must not read any letter)
    originals = {section_key(p): p for p in manuscript_files(original) if not is_letter(p)}
    # REV2 is reviewed against the submitted REV1 text: overlay the earlier revision folders on the original
    number = re.fullmatch(r'REV(\d+)', revised.name, flags=re.IGNORECASE)
    if number and revised.parent.name.lower() == 'revision':
        for earlier in range(1, int(number.group(1))):
            folder = pathrules.child(revised.parent, f'REV{earlier}')  # a linked one is an error, not skipped
            if folder is not None:
                originals.update({section_key(p): p for p in manuscript_files(folder) if not is_letter(p)})
    # what the packet will hold, read and diffed now (a file that is not UTF-8 fails here, before any clearing)
    shown = comments.read_bytes()
    planned = []
    for new in manuscript_files(revised):
        if is_letter(new):
            continue
        old = originals.get(section_key(new))
        diff = None if old is None else '\n'.join(difflib.unified_diff(
            old.read_text(encoding='utf-8').splitlines(), new.read_text(encoding='utf-8').splitlines(),
            fromfile=old.name, tofile=new.name, lineterm='')) + '\n'
        planned.append((new.name, new.read_bytes(), old and old.name, old and old.read_bytes(), section_key(new), diff))
    # sections the revision left unchanged, so an answer that points to text already in the manuscript can be
    # checked ("reported in the Results; no change needed")
    revised_keys = {section_key(p) for p in manuscript_files(revised) if not is_letter(p)}
    unchanged = [(p.name, p.read_bytes()) for key, p in sorted(originals.items()) if key not in revised_keys]
    previous = out / 'packet.json'
    old_digests = json.loads(previous.read_text(encoding='utf-8')).get('sha256', {}) if previous.is_file() else None
    built = {k.replace('\\', '/') for k in old_digests or {}}
    for folder in ('revised', 'original', 'diffs'):  # only files an earlier packet built are ever cleared
        foreign = [f for f in sorted((out / folder).rglob('*')) if (f.is_file() or f.is_symlink())
                   and f.relative_to(out).as_posix() not in built] if (out / folder).is_dir() else []
        if foreign or (old_digests is None and (out / folder).exists()):
            shown = foreign[0].relative_to(out).as_posix() if foreign else folder + '/'
            raise ValueError(f'{out} holds {shown}, which no packet built; move it or write the packet to a new folder')
    for folder in ('revised', 'original', 'diffs'):  # a section left out this time must not linger from last time
        shutil.rmtree(out / folder, ignore_errors=True)
    (out / 'reviewer_comments.md').write_bytes(shown)
    files = []
    for name, data, old_name, old_data, key, diff in planned:
        (out / 'revised').mkdir(exist_ok=True)
        (out / 'revised' / name).write_bytes(data)
        if old_name:
            (out / 'original').mkdir(exist_ok=True)
            (out / 'original' / old_name).write_bytes(old_data)
            (out / 'diffs').mkdir(exist_ok=True)
            (out / 'diffs' / f'{key}.diff').write_text(diff, encoding='utf-8')
        files.append(name)
    for name, data in unchanged:
        (out / 'original').mkdir(exist_ok=True)
        (out / 'original' / name).write_bytes(data)
    blocks = [f'## {cid}\nexpectation: \nblind_verdict: \nanchor: \nfinal_verdict: \nfinal_anchor: \nbasis: \nnew_issue: none\n'
              for cid in ids]
    template = ('# Letter-blind re-review record\n\n'
                'Phase 1: fill every `expectation` before opening revised/ or diffs/.\n'
                'Phase 2A: fill `blind_verdict` (' + ' | '.join(VERDICTS) + ') and `anchor` (file: "quoted text") '
                'from original/, revised/ and diffs/ only (original/ also holds the sections the revision left unchanged).\n'
                'Phase 2B: then read the response letter and fill `final_verdict`; if it differs from the blind '
                'verdict, `basis` must be one of ' + ', '.join(BASES) + ', and an upgraded verdict needs `final_anchor` '
                '(where in the revised text the change is; for a section the revision left unchanged, original/<file>: "quoted text").\n'
                '`new_issue`: none, or "regression: ..." / "previously_missed: ...".\n\n' + '\n'.join(blocks))
    verdicts = out / 'verdicts.md'
    now = digests(out)
    if verdicts.exists() and old_digests is not None and old_digests != now:
        # the verdicts judged another packet: keep them beside it, never as the record of this one
        from datetime import datetime
        stamp, n = datetime.now().strftime('%Y%m%d-%H%M%S'), 1
        target = out.parent / f'{out.name}.verdicts.superseded-{stamp}.md'
        while target.exists():  # two rebuilds in one second keep both
            n += 1
            target = out.parent / f'{out.name}.verdicts.superseded-{stamp}-{n}.md'
        verdicts.rename(target)
    if not verdicts.exists():
        verdicts.write_text(template, encoding='utf-8')
    manifest = {'comments': ids, 'revised_sections': files, 'unchanged_sections': [n for n, _ in unchanged],
                'sha256': now}
    (out / 'packet.json').write_text(json.dumps(manifest, indent=1), encoding='utf-8')
    return manifest


def parse_record(text: str) -> dict:
    matches = list(BLOCK.finditer(text))
    record = {}
    for i, match in enumerate(matches):
        body = text[match.end():matches[i + 1].start() if i + 1 < len(matches) else len(text)]
        record[match.group(1)] = {k: v.strip() for k, v in FIELD.findall(body)}
    return record


ANCHOR_RE = re.compile(r'\s*(revised/|original/)?([^\s:"\']+\.(?i:md))\s*(?:\((?:line|lines|l\.)\s*[\d\s,-]+\))?\s*:\s*'
                       r'(?:"(.+?)"|\u201c(.+?)\u201d|\'(.+?)\')\s*')


def quote_problem(folder: Path, anchor: str, required: bool = False) -> str | None:
    """An anchor written as file: "quoted text" (or 'quoted', with an optional (line N)) must quote text that is in
    that revised file of the packet. required: the anchor must have that checkable form (an upgraded verdict)."""
    match = ANCHOR_RE.fullmatch(anchor or '')
    if not match:
        return ('must name a revised file and quote it (05_results_REV1.md: "quoted text")'
                if required and (anchor or '').strip() else None)
    name = match.group(2)
    revised = (folder / 'revised').resolve()
    target = (revised / name).resolve()
    where = 'revised/'
    if match.group(1) != 'revised/' and not (target.parent == revised and target.is_file()):
        # a section the revision left unchanged is quoted from original/; a revised one never is
        original = (folder / 'original').resolve()
        candidate = (original / name).resolve()
        changed = {section_key(p) for p in manuscript_files(folder / 'revised')}
        if candidate.parent == original and candidate.is_file() and section_key(candidate) not in changed:
            target, where = candidate, 'original/'
        elif match.group(1) == 'original/':
            return f'names original/{name}, which is not an unchanged section of the packet (quote revised/)'
    if where == 'revised/' and (target.parent != revised or not target.is_file()):
        return f'names {name}, which is not in revised/ (nor an unchanged section in original/)'
    quote = next(g for g in match.groups()[2:] if g)
    flat = lambda t: ' '.join(re.sub(r'[*_`]', '', t).split()).casefold()  # noqa: E731  (emphasis is formatting)
    if flat(quote) not in flat(target.read_text(encoding='utf-8')):
        return f'quotes text that is not in {where}{name}'
    return None


def check(verdicts: Path) -> list[str]:
    verdicts = pathrules.absolute(verdicts)
    folder = verdicts.parent
    problems = []
    manifest_path = folder / 'packet.json'
    root = pathrules.paper_root(folder)
    if (manifest_path.is_symlink() or verdicts.is_symlink() or pathrules.is_link(folder)
            or (root is not None and pathrules.linked(root, verdicts))):
        return [f'{folder}: the packet folder, packet.json and verdicts.md must be the files themselves, not links '
                '(or reached through one); rebuild the packet']
    if not manifest_path.is_file():
        return [f'{manifest_path} missing: build the packet with `manuwright blind-review packet` first']
    manifest = json.loads(manifest_path.read_text(encoding='utf-8'))
    leaked = [name for name in manifest.get('sha256', {}) if LETTER.search(Path(name).name)
              and name != 'reviewer_comments.md']
    problems += [f'packet contains {name}: the blind phase must not see the response letter' for name in leaked]
    # the verdicts are about the packet as built: a file added, changed or removed afterwards breaks that link
    recorded, now = {k.replace('\\', '/'): v for k, v in manifest.get('sha256', {}).items()}, digests(folder)
    problems += [f'packet file {name} changed after the packet was built; rebuild the packet' for name in recorded
                 if name in now and now[name] != recorded[name]]
    problems += [f'packet file {name} is missing; rebuild the packet' for name in recorded if name not in now]
    problems += [f'{name} was added to the packet after it was built; the blind phase must see only the packet'
                 for name in now if name not in recorded]
    problems += [f'packet contains {name}: it reads like the response letter' for name in now
                 if name.lower().endswith('.md') and name != 'reviewer_comments.md' and is_letter(folder / name)]
    record = parse_record(verdicts.read_text(encoding='utf-8'))
    if not manifest.get('comments'):
        problems.append('the packet has no reviewer comments, so nothing was reviewed; rebuild it with numbered comments')
    for cid in manifest.get('comments', []):
        entry = record.get(cid)
        if entry is None:
            problems.append(f'{cid}: no block in {verdicts.name}')
            continue
        if not entry.get('expectation'):
            problems.append(f'{cid}: Phase 1 expectation is empty')
        blind, final = entry.get('blind_verdict', '').upper(), entry.get('final_verdict', '').upper()
        if blind not in VERDICTS:
            problems.append(f'{cid}: blind_verdict must be one of {", ".join(VERDICTS)}')
        elif blind != 'CANNOT_VERIFY' and not entry.get('anchor'):
            problems.append(f'{cid}: blind verdict {blind} needs an anchor in the revised manuscript')
        raised = blind in VERDICTS and final in VERDICTS and VERDICTS.index(final) < VERDICTS.index(blind)
        for field in ('anchor', 'final_anchor'):
            # a blind verdict that judged the text quotes it; an upgraded final verdict quotes the change
            # (NOT_ADDRESSED and CANNOT_VERIFY found nothing to quote)
            required = raised if field == 'final_anchor' else blind in ('FULLY', 'PARTIALLY', 'MADE_WORSE')
            missing = quote_problem(folder, entry.get(field, ''), required=required)
            if missing:
                problems.append(f'{cid}: {field} {missing}')
        if final not in VERDICTS:
            problems.append(f'{cid}: final_verdict must be one of {", ".join(VERDICTS)}')
        elif blind in VERDICTS and final != blind and entry.get('basis', '').split(':')[0].strip() not in BASES:
            problems.append(f'{cid}: verdict changed {blind} -> {final} after reading the letter without a basis '
                            f'({", ".join(BASES)})')
        elif final not in PASSING:
            problems.append(f'{cid}: final verdict {final}')
        elif blind in VERDICTS and VERDICTS.index(final) < VERDICTS.index(blind) and not entry.get('final_anchor'):
            # the letter convinced the reviewer: the change must still be visible in the revised text
            problems.append(f'{cid}: upgraded {blind} -> {final} after the letter needs final_anchor (revised file and '
                            'quoted text); a change that is only in the letter is a ghost revision')
        issue = entry.get('new_issue', 'none').strip().lower()
        if issue not in ('', 'none') and not issue.startswith(('regression:', 'previously_missed:')):
            problems.append(f'{cid}: new_issue must be none, "regression: ..." or "previously_missed: ..."')
        elif issue.startswith('regression:'):
            problems.append(f'{cid}: regression introduced by the revision: {entry["new_issue"][11:].strip()}')
    return problems


def main(argv: list[str] | None = None) -> int:
    try:
        sys.stdout.reconfigure(encoding='utf-8')
    except Exception:
        pass
    parser = argparse.ArgumentParser(prog='manuwright blind-review', description='Letter-blind re-review packet and record check')
    sub = parser.add_subparsers(dest='action', required=True)
    pk = sub.add_parser('packet')
    pk.add_argument('--comments', required=True)
    pk.add_argument('--original', default='drafts')
    pk.add_argument('--revised', required=True)
    pk.add_argument('--out', required=True)
    ck = sub.add_parser('check')
    ck.add_argument('verdicts')
    args = parser.parse_args(argv)
    if args.action == 'packet':
        try:
            manifest = packet(Path(args.comments), Path(args.original), Path(args.revised), Path(args.out))
        except ValueError as exc:
            print(f'error: {exc}', file=sys.stderr)
            return 1
        print(f"Blind packet: {args.out} ({len(manifest['comments'])} comments, "
              f"{len(manifest['revised_sections'])} revised sections; response letter withheld).")
        print(f'Fill {Path(args.out) / "verdicts.md"} phase by phase, then: manuwright blind-review check '
              f'{Path(args.out) / "verdicts.md"}')
        return 0
    try:
        problems = check(Path(args.verdicts))
    except ValueError as exc:  # a link added to the packet
        problems = [str(exc)]
    for problem in problems:
        print(f'FAIL: {problem}')
    print('PASS: letter-blind re-review complete; record response_alignment in the phase 8 gate.' if not problems
          else f'{len(problems)} problem(s).')
    return 1 if problems else 0


if __name__ == '__main__':
    raise SystemExit(main())
