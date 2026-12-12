# Academic Paper Writing Project (v1.11.24)

@WORKFLOW.md

The line above loads `WORKFLOW.md`, the shared workflow for every runtime (Claude Code, Codex, Antigravity): research configuration, the numbered rules and the phase workflow. It is authoritative; this file only adds what is specific to Claude Code and to work on the engine itself.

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
- Every change to code, hooks or docs ships as a release in the same change, without asking each time:
  - Update the docs the change affects (`docs/`, `WORKFLOW.md`, `AGENTS.md`, `review/gates/_TEMPLATE.GATE.md`, READMEs). Code without matching docs is not done.
  - Bump the version: patch by default; minor only for a milestone (several features or a workflow change); major for a break. The version lives in every file `git grep -l <old version> -- . ':!CHANGELOG*'` lists (headers, `harness/__init__.py`, the four plugin manifests, READMEs, installers, manuals; a test checks the manifests agree). A changed doc with its own header version (`verification_protocol.md`, `harness_guide.md`) bumps that too.
  - Add `### vX.Y.Z (YYMMDD)` to `CHANGELOG.md` and its `.ko`/`.ja`/`.zh` copies.
  - Check `manuwright --help` and usage strings still match.
  - Commit and push to `main` once the tests pass. `release.yml` then tags `vX.Y.Z`, makes the GitHub Release and publishes to PyPI. macOS runners are sometimes cancelled for capacity: `gh run rerun <id> --failed`.
- Ask before committing or pushing when private or patient data could be staged, the change is large or destructive, manuscript work under `drafts/` would be swept in, or history would be rewritten (amend, force-push, revert). These cannot be undone once public.
- Paths: every path rule lives in `harness/paths.py`. A link inside a paper on a path a tool reads or writes is refused ("use the file itself"), never followed case by case. Do not add per-case link handling.
- Document current behaviour in `docs/harness_guide.md` under "Rules the checks apply" (edit the topic, do not append a dated paragraph). Release history belongs in the CHANGELOGs only.
- Real manuscripts belong in a separate private paper folder (`manuwright init`), never in this repository.
