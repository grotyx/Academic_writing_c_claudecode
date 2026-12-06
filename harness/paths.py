"""Paths in a paper folder: one set of rules for the hooks, the harness, the checkers and the CLI.

Four review rounds found the same kind of bug in many copies of these rules (a link, "..", a differently cased
name or a multi-paper layout making a check read the wrong file). Every caller now uses these functions.
Standard library only: the hooks and standalone scripts import it too.

- key(value): a path as written in a manifest, ledger or letter, in one spelling ('/' and '..' folded).
- places(path): where a path is asked for and where it really is; a gate judges both.
- paper_root(path), relative(root, path), parts(root, path): position inside the paper, names casefolded.
- confined(root, path): the real file, refused when it leads outside root or (by default) passes a link.
- child, revision_folder, section_file: names found in any case; a link there is an error, never skipped.
- files(directory, suffix): regular files in any case of the suffix, links skipped.
- keep_backup(path): name.bak without ever writing through a link.
"""
from __future__ import annotations

import ntpath
import os
import posixpath
from datetime import datetime
from pathlib import Path

PAPER_MARKERS = ('project.json', 'WORKFLOW.md')


def key(value) -> str:
    """'drafts\\x.md', './drafts/sub/../x.md' -> 'drafts/x.md'. A drive or share (C:, //server/share) is kept."""
    text = str(value or '')
    drive, rest = ntpath.splitdrive(text) if len(text) > 1 and (text[1] == ':' or text[:2] in ('\\\\', '//')) \
        else ('', text)
    rest = rest.replace('\\', '/')
    folded = posixpath.normpath(rest) if rest else ''
    folded = '' if folded == '.' else folded
    return drive.replace('\\', '/') + folded


def lexical(path, cwd=None) -> Path:
    """Absolute, '.' and '..' folded, links not followed; backslashes read as separators."""
    return Path(os.path.normpath(absolute(path, cwd)))


def absolute(path, cwd=None) -> Path:
    """Absolute with backslashes read as separators, '..' kept: the path the operating system would open (after a
    link, '..' goes up from the link's target, not from the link)."""
    path = Path(str(path).replace('\\', '/'))
    if not path.is_absolute():
        path = Path(os.path.abspath(str(cwd).replace('\\', '/') if cwd else os.getcwd())) / path
    return path


def real(path, strict: bool = False) -> Path:
    """The path with every link followed, as the operating system opens it. A link loop: the path itself, or
    ValueError when strict."""
    try:
        return Path(path).resolve()
    except (OSError, RuntimeError) as exc:  # a link loop
        if strict:
            raise ValueError(f'{path} is a link loop') from exc
        return Path(path)


def places(path, cwd=None) -> list[Path]:
    """Where the path is asked for (as written, '..' folded) and where it really is (links followed, '..' after a
    link from the link's target); one entry if the same."""
    return list(dict.fromkeys([lexical(path, cwd), real(absolute(path, cwd))]))


def relative(root, path) -> Path | None:
    """path below root, as written ('..' folded, links inside root not followed). A link to root itself
    (/tmp -> /private/tmp, an alias of the paper folder) is root. None outside root."""
    path, root_real = lexical(path), real(root)
    for base in (lexical(root), root_real):
        if path.is_relative_to(base):
            return path.relative_to(base)
    # the outermost folder that is the paper (an alias such as /tmp/paper), so a link to the paper further down
    # (paper/sub/loop -> paper) stays a link on the way
    return next((path.relative_to(p) for p in reversed((path, *path.parents)) if real(p) == root_real), None)


def parts(root, path) -> tuple[str, ...] | None:
    """Folder and file names from root down to path, casefolded (Drafts/ and drafts/ are one folder)."""
    rel = relative(root, path)
    return None if rel is None else tuple(p.casefold() for p in rel.parts)


def paper_root(path) -> Path | None:
    """The nearest folder at or above path holding project.json or WORKFLOW.md (a paper or the template)."""
    path = lexical(path)
    return next((f for f in [path, *path.parents] if any((f / m).is_file() for m in PAPER_MARKERS)), None)


def linked(root, path) -> bool:
    """A link on the way from root (exclusive) down to path (inclusive), or path outside root."""
    rel = relative(root, path)
    if rel is None or real(absolute(path)) != real(lexical(path)):  # '..' after a link leads elsewhere
        return True
    current = Path(root)
    for part in rel.parts:
        current = current / part
        if current.is_symlink():
            return True
    return False


def confined(root, path, links: bool = False) -> Path:
    """The real path of path, which must lie in root; links=False: no link on the way either. ValueError else."""
    target = real(absolute(path), strict=True)
    if not target.is_relative_to(real(root)):
        raise ValueError(f'{path} leads outside {root}')
    if not links and linked(root, path):
        raise ValueError(f'{path} is or passes through a link; use the file itself')
    return target


def child(folder, name: str) -> Path | None:
    """The entry of folder called name in any case (Revision, rev2, .MD). None if absent. ValueError if it is a
    link (a linked revision folder could lead anywhere: it is an error, never silently skipped) or if two
    entries differ only in case."""
    folder = Path(folder)
    if folder.is_symlink():
        raise ValueError(f'{folder} is a link; revision and section folders must be the folders themselves')
    if not folder.is_dir():
        return None
    found = sorted(f for f in folder.iterdir() if f.name.casefold() == name.casefold())
    if not found:
        return None
    if len(found) > 1:
        raise ValueError(f'{folder} has {len(found)} entries named {name} in different cases; keep one')
    pick = found[0]
    if pick.is_symlink():
        raise ValueError(f'{pick} is a link; revision and section files must be the files themselves')
    return pick


def revision_folder(draft_root, number: int) -> Path | None:
    """drafts[/paper]/revision/REV<n>/ in any case; None if there is none; ValueError if linked."""
    base = child(draft_root, 'revision')
    return child(base, f'REV{number}') if base is not None and base.is_dir() else None


def section_file(folder, stem: str, number: int | None = None) -> Path | None:
    """stem_REV<n>.md, else stem.md, in folder, in any case."""
    if folder is None:
        return None
    for name in ([f'{stem}_REV{number}.md'] if number else []) + [f'{stem}.md']:
        found = child(folder, name)
        if found is not None and found.is_file():
            return found
    return None


def files(directory, suffix: str, recursive: bool = True) -> list[Path]:
    """Regular files ending in suffix (any case: .CSV, .MD) in directory, sorted; links are skipped."""
    directory = Path(directory)
    if not directory.is_dir() or directory.is_symlink():
        return []
    found, here = [], real(directory)
    for entry in sorted(directory.iterdir()):
        if entry.is_symlink() or real(entry) != here / entry.name:  # a link, or a Windows junction
            continue
        if entry.is_dir():
            found += files(entry, suffix, recursive) if recursive else []
        elif entry.is_file() and entry.name.lower().endswith(suffix.lower()):
            found.append(entry)
    return found


def keep_backup(path) -> Path:
    """Copy path to name.bak, created anew (never through a link); an earlier, different .bak is kept and the copy
    goes to a dated name (-1, -2 in one second)."""
    path = Path(path)
    data = path.read_bytes()
    backup = path.with_name(path.name + '.bak')
    if not backup.is_symlink() and backup.is_file() and backup.read_bytes() == data:
        return backup  # the same bytes are kept already
    if not backup.is_symlink() and not backup.exists():
        try:
            with open(backup, 'xb') as out:
                out.write(data)
            return backup
        except FileExistsError:
            pass
    stamp, n = datetime.now().strftime('%Y%m%d-%H%M%S'), 0
    while True:
        backup = path.with_name(f"{path.name}.{stamp}{'-' + str(n) if n else ''}.bak")
        try:
            with open(backup, 'xb') as out:
                out.write(data)
            return backup
        except FileExistsError:
            n += 1
