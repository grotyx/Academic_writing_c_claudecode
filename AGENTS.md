# Agent Instructions

Before doing any work, read `WORKFLOW.md` in full. `WORKFLOW.md` is the authoritative project instruction file; this `AGENTS.md` file only summarizes non-negotiable rules for agent startup.

This repository is an academic manuscript-writing workflow. Treat `WORKFLOW.md` as the source of truth for project structure, phase rules, citation integrity, statistical-analysis requirements, drafting order, QC, and finalization. If this file and `WORKFLOW.md` ever conflict, follow `WORKFLOW.md`.

## Core Rules

- Read and follow `WORKFLOW.md` before making workflow, manuscript, analysis, or documentation changes.
- Do not fabricate references, citations, statistics, patient counts, p-values, confidence intervals, or journal requirements.
- Check `knowledge/evidence.md` before citing literature or adding new references.
- Keep reference evidence under `knowledge/`; keep writing-style material under `Style/`.
- Do not commit copyrighted PDFs or private/local style-anchor summaries.
- Commit public workflow files such as `Style/style_guide.md`, `Style/terminology.md`, documentation, templates, and scripts when appropriate.
- Cross-runtime review: from Codex (or any shell) you can pull in Claude's adversarial review with `python scripts/critical_review.py --target <file> --include-claude` (shells out to `claude -p`); OpenRouter models via `--models-file scripts/critical_models.txt`. See `docs/critical_review_protocol.md`.

## Protected Local Files

Never stage or commit these unless the user explicitly overrides the rule:

- `knowledge/pdf/`
- `Style/PDF/**/*.pdf`
- `Style/PDF/**/*.PDF`
- `Style/own/*.md` except `Style/own/example_*.md`
- `Style/landmark/*.md`
- `Style/target_journal/*.md`
- `profile/` — except the tracked public templates `profile/example_authors.md`
  and `profile/example_journals.md`. Never move real author data into them.

## Manuscript Workflow

Follow `WORKFLOW.md`: plan-first (Rules 7-8), gates (Rule 9), grounding (Rule 1), drafting order and QC. Cite an evidence entry only when its Source Status is `verified`, `full-text-reviewed` or `abstract-only` (the last needs claim-scope review). Hooks do not see shell writes or other runtimes, so run `python -m harness verify` before calling a step done.

## Git Hygiene

- Before committing, inspect `git status`, `git diff`, and recent commits.
- Stage only intentional public workflow files and manuscript templates.
- Verify no PDFs or private anchor summaries are staged before committing.
- Ask before rewriting history, amending commits, force-pushing or reverting user changes; they cannot be undone once pushed.
- **Engine changes (docs, version bump, CHANGELOGs, release, when to ask before pushing):** follow "Working on the engine" in `CLAUDE.md`.
- **Paper agent rules:** when `docs/agent_bootstrap.md` changes, append its new hash to `docs/agent_bootstrap.sha256` (LF, no BOM; a test checks it). Automatic refreshes replace only paper rule files whose hash is in that list.
- **Product name:** write it ManuWright in prose, titles and messages; the command, Python package, paths (`~/.manuwright`), plugin and skill ids stay lowercase `manuwright`.

## Shared commands

See `docs/harness_guide.md`. Use `python -m harness doctor`, then manifest-based `verify`, `packet`, `status`, and gated `build`. Missing required review is BLOCKED, not PASS. Never invent approval receipts or independent review.
