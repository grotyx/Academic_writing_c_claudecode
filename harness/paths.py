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

import errno
import ntpath
import os
import posixpath
import re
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
        base = Path(str(cwd).replace('\\', '/')) if cwd else Path(os.getcwd())
        path = (base if base.is_absolute() else Path(os.getcwd()) / base) / path  # '..' in cwd kept too
    return path


def real(path, strict: bool = False) -> Path:
    """The path with every link followed, as the operating system opens it. A link loop: the path itself, or
    ValueError when strict."""
    try:
        found = Path(path).resolve()
        if strict:  # Python 3.13+ returns a loop as a path instead of raising
            try:
                os.stat(found)
            except OSError as exc:
                if exc.errno == errno.ELOOP or found.is_symlink():
                    raise RuntimeError(exc) from exc
        return found
    except (OSError, RuntimeError) as exc:  # a link loop
        if strict:
            raise ValueError(f'{path} is a link loop') from exc
        return Path(path)


def is_link(path) -> bool:
    """A symbolic link, or a Windows directory junction (which is_symlink() does not report)."""
    path = Path(path)
    if path.is_symlink():
        return True
    if os.name != 'nt' or not path.exists():
        return False
    junction = getattr(os.path, 'isjunction', None)  # Python 3.12+
    if junction is not None:
        return junction(path)
    return str(real(path)).casefold() != str(real(path.parent) / path.name).casefold()


def climbs_link(path) -> bool:
    """A '..' that goes up from a link, a file or a missing folder ('a/link/../x.md'): the operating system does not
    open what the path reads as, so it is refused wherever a link is."""
    path = Path(path)
    current = Path(path.anchor)
    for part in path.parts[1:]:
        if part == '..':
            if is_link(current) or not current.is_dir():
                return True
            current = current.parent
        else:
            current = current / part
    return False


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
    same = lambda p: real(p) == root_real or (p.exists() and root_real.exists() and os.path.samefile(p, root_real))
    # the outermost folder that is the paper (an alias such as /tmp/paper), so a link to the paper further down
    # (paper/sub/loop -> paper) stays a link on the way
    return next((path.relative_to(p) for p in reversed((path, *path.parents)) if same(p)), None)


def parts(root, path) -> tuple[str, ...] | None:
    """Folder and file names from root down to path, casefolded (Drafts/ and drafts/ are one folder)."""
    rel = relative(root, path)
    return None if rel is None else tuple(p.casefold() for p in rel.parts)


def manifests(folder) -> list[Path]:
    """The manifests of a folder of several papers: project.<paper>.json beside drafts/<paper>/, data/<paper>/ ...
    (a link is not a manifest)."""
    folder = Path(folder)
    try:
        return sorted(m for m in folder.glob('project.*.json') if m.is_file() and not m.is_symlink())
    except OSError:
        return []


def paper_root(path) -> Path | None:
    """The nearest folder at or above path holding project.json, WORKFLOW.md (a paper or the template) or the
    project.<paper>.json manifests of several papers."""
    path = lexical(path)
    return next((f for f in [path, *path.parents]
                 if any((f / m).is_file() for m in PAPER_MARKERS) or manifests(f)), None)


def manifest(path) -> Path | None:
    """The manifest that governs path (a folder or a file): the paper's project.json; in a folder of several
    papers the project.<paper>.json named by the paper subfolder path lies in (drafts/<paper>/, data/<paper>/,
    results/<paper>/ ...), or the only one there. None when there is none or several and path names no paper."""
    root = paper_root(path)
    if root is None or (root / 'project.json').is_file():
        return root / 'project.json' if root is not None and (root / 'project.json').is_file() else None
    found = manifests(root)
    below = relative(root, lexical(path))
    if below is not None and len(below.parts) >= 2:
        named = root / f'project.{below.parts[1]}.json'
        if named in found:
            return named
    return found[0] if len(found) == 1 else None


def linked(root, path) -> bool:
    """A link on the way from root (exclusive) down to path (inclusive), or path outside root."""
    rel = relative(root, path)
    if rel is None or climbs_link(absolute(path)):  # '..' after a link leads elsewhere
        return True
    current = Path(root)
    for part in rel.parts:
        current = current / part
        if is_link(current):
            return True
    return False


def confined(root, path, links: bool = False) -> Path:
    """The real path of path, which must lie in root; links=False: no link on the way either. ValueError else."""
    target = real(absolute(path), strict=True)
    if not target.is_relative_to(real(root)) and relative(root, target) is None:  # MyPaper vs mypaper: one folder
        raise ValueError(f'{path} leads outside {root}')
    if not links and linked(root, path):
        raise ValueError(f'{path} is or passes through a link; use the file itself')
    return target


def child(folder, name: str) -> Path | None:
    """The entry of folder called name in any case (Revision, rev2, .MD). None if absent. ValueError if it is a
    link (a linked revision folder could lead anywhere: it is an error, never silently skipped) or if two
    entries differ only in case."""
    folder = Path(folder)
    if is_link(folder):
        raise ValueError(f'{folder} is a link; revision and section folders must be the folders themselves')
    if not folder.is_dir():
        return None
    found = sorted(f for f in folder.iterdir() if f.name.casefold() == name.casefold())
    if not found:
        return None
    if len(found) > 1:
        raise ValueError(f'{folder} has {len(found)} entries named {name} in different cases; keep one')
    pick = found[0]
    if is_link(pick):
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
    if not directory.is_dir() or is_link(directory):
        return []
    found, here = [], real(directory)
    for entry in sorted(directory.iterdir()):
        if is_link(entry) or real(entry) != here / entry.name:  # a link, or a Windows junction
            continue
        if entry.is_dir():
            found += files(entry, suffix, recursive) if recursive else []
        elif entry.is_file() and entry.name.lower().endswith(suffix.lower()):
            found.append(entry)
    return found


def section_files(items) -> list[Path]:
    """A folder means its numbered sections (01_title.md ... 07_conclusion.md) in manuscript order; links are
    refused. A folder without any (drafts/ holding paper1_x/ subfolders) is an error, never a silent clean pass."""
    out = []
    for item in map(Path, items):
        if is_link(item):
            raise ValueError(f'{item} is a link; use the file itself')
        if item.is_dir():
            found = [f for f in files(item, '.md', recursive=False) if re.match(r'\d\d_', f.name)]
            if not found:
                raise ValueError(f'no numbered section files (NN_name.md) in {item}; name the paper folder or the files')
            out += found
        else:
            out.append(item)
    return out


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
