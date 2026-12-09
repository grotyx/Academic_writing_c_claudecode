# Academic Paper Writing Project (v1.11.14)

@WORKFLOW.md

The line above loads `WORKFLOW.md`, the shared workflow for every runtime (Claude Code, Codex, Gemini): research configuration, the numbered rules and the phase workflow. It is authoritative; this file only adds what is specific to Claude Code and to work on the engine itself.

## Where to look

| Need | File |
|---|---|
| Rules and phases | `WORKFLOW.md` |
| Commands, manifest, profiles, the rules every check applies | `docs/harness_guide.md` |
| A walk-through for authors (en, ko) | `docs/manual.md`, `docs/manual.ko.md` |
| Full command catalog and folder layout | `docs/workflow_reference.md` |
| Protected files and git hygiene | `AGENTS.md` |
| What changed in each release | `CHANGELOG.md` (+ `.ko`, `.ja`, `.zh`) |

## Claude Code specifics

- Hooks in `.claude/settings.json` (plan-first gate, lint, style mode) and the slash commands are conveniences. They do not replace `python -m harness verify` and do not authorize sending data to an external provider. On Windows the hook launcher needs a POSIX `sh` (for example Git Bash).
- `python -m harness doctor` shows the installed capabilities without sending data. Use a project manifest (`project.json`) for verification and submission builds.

## Working on the engine

- Tests: `python -m pytest -q` (needs `requirements-dev.txt`). Every behaviour change gets a regression test that fails on the old code.
- Rule 12 in `WORKFLOW.md`: a code change updates the affected docs, bumps the version (patch by default) and the four CHANGELOGs, then commits and pushes once the tests pass. The release workflow tags and publishes to PyPI. Check `manuwright --help` before a release.
- Paths: every path rule lives in `harness/paths.py`. A link inside a paper on a path a tool reads or writes is refused ("use the file itself"), never followed case by case. Do not add per-case link handling.
- Document current behaviour in `docs/harness_guide.md` under "Rules the checks apply" (edit the topic, do not append a dated paragraph). Release history belongs in the CHANGELOGs only.
- Real manuscripts belong in a separate private paper folder (`manuwright init`), never in this repository.
