# Changelog

### v1.11.27 (261216)

- The one-line Windows installer has been tested on a real PC: the READMEs and the manuals say so and tell Windows users to run it in a normal (not administrator) PowerShell, instead of "written but not yet tested".

### v1.11.26 (261212)

- WORKFLOW.md states each plan-first rule once, with its reason: Rules 7 and 8 had the same requirement three or four times ("반드시", "NEVER", "refuse"), now one sentence saying why (an analysis chosen after seeing results cannot be reported as pre-planned; prose written before the plan is mostly rewritten). Capitals-only emphasis ("MUST FOLLOW", "MANDATORY", "3 rounds CRITICAL", "ALWAYS") became plain wording. The citation-integrity and gate rules and the STOP table are unchanged.

### v1.11.25 (261212)

- The four "Dr." personas (Researcher A, Researcher B, Statistician, Editor) are now review lenses in `docs/expert_roles.md`: clinical, methods, statistics and editorial checklists of what to check and which questions to answer, without invented years of experience or role-play. The editorial lens takes sentence length, voice and hedging from the measured section cards instead of a fixed rule. A lens applied by the writing model is self-review, not independent review. WORKFLOW.md, the overviews, the section stubs and the statistics guide follow.
- `init --refresh-rules` says "you wrote or edited them" when it keeps more than one file.

### v1.11.24 (261212)

- Fixes from a review of v1.11.22-v1.11.23. A paper's unedited `GEMINI.md` is removed only when `AGENTS.md` is there to take its place, so a paper is never left without rules for Antigravity; a locked file is tried again next time without hiding the other updates; the message no longer promises a `.bak` for a removed file.
- Model recommendations ("Opus recommended", "Plan with Opus, write with Sonnet") are gone from the guides, templates and the drafting protocol; they now point to Rule 11 (choose by capability) and Rule 9 (a verifier from a different company first). The rule files name Antigravity instead of Gemini CLI. Changed guides bumped their own version.

### v1.11.23 (261212)

- `GEMINI.md` is gone: Antigravity reads `AGENTS.md`. `manuwright init` no longer writes it, and a rules refresh (update, session start, `init --refresh-rules`) removes a paper's unedited copy that ManuWright wrote; an edited one stays. The engine repository's `GEMINI.md` is deleted too.
- Shorter rule files: `AGENTS.md` points to `WORKFLOW.md` instead of restating the manuscript workflow; Rule 9's hook paragraph says what the hooks enforce and leaves the details to `docs/harness_guide.md`; the optional TodoWrite note in Rule 4 is gone.

### v1.11.22 (261212)

- The medical-kag MCP is no longer part of the workflow. `docs/medical_kag_protocol.md` is removed; `/suggest-citation`, `/verify-claims`, `/cite-stance`, `/evidence-table` and `docs/citation_assist_protocol.md` now read `knowledge/evidence.md` and, when connected, the Obsidian library (RefWright, `rag-obsidian`). Rule 1 and the STOP table name the library and `manuwright evidence import-obsidian`.
- The engine's release rule (docs, version bump, CHANGELOGs, commit and push) moved from `WORKFLOW.md` Rule 12 to "Working on the engine" in `CLAUDE.md`, so agents in paper folders no longer receive it through `manuwright rules`. `AGENTS.md` points there. `GEMINI.md` now says Antigravity can be the independent verifier; the Phase 2 and 3 model recommendations are gone.

### v1.11.21 (261209)

- `manuwright check` reported a connected Obsidian library as not connected when the vault path held Korean (or other composed) characters, such as `OneDrive-개인`: macOS lists the vault in NFD and the agents store it in NFC. Paths now compare in NFC.

### v1.11.20 (261209)

- Several papers in one folder (one `project.<paper>.json` per paper, files in `drafts/<paper>/`, `data/<paper>/`, `results/<paper>/` ...): commands find the paper's manifest from inside its subfolder without `--project` and name the manifests at the top; `gate --cross-check numbers` reads the checked file's own manifest (exemptions, `results`); verifiers of a paper's Methods and Results get `data/<paper>/py/*.py` and its environment lock.

### v1.11.19 (261209)

- `manuwright init --refresh-rules` in a folder without project.json (an older paper that copied the template) no longer creates a new paper there (project.json, a blank draft plan, .gitignore, GEMINI.md); it changes nothing and points to the migration guide.

### v1.11.18 (261209)

Fixes from the third end-to-end run (v1.11.17, Claude Sonnet writing, Codex gpt-6.1-terra and Antigravity gemini-4-neon-low verifying).
- `manuwright build --draft` makes the preview from the written sections from the command line too (v1.11.17 fixed only the function).
- Imported library entries keep PubMed's initials whole (`Chin BZ`, not `Chin B`) and say that Source Status stays abstract-only until a person reads the full text.
- Gate `round` counts fix/re-verify attempts (0 = first verdict). Past 2, `verify` now fails the entry as `manuwright gate` does, unless the entry records the author's own `author_decision:`.
- `gate --cross-check numbers` applies the paper's `numeric_exemptions` and `numeric_allow`, so it no longer contradicts `verify`.
- A checklist with only BLOCKED items (author facts such as funding) is BLOCKED, not FAIL, and open items are listed with their names.
- `critical-review --role verifier --out` writes `gate_entry.md`, a ledger block ready to append; Methods and Results verifiers also get `data/py/*.py` and `data/environment.lock.txt`. The verifier prompt checks numbers attributed to cited studies against evidence.md and lets a cited study's own term stand.
- Number checks treat named time points ("at 12 months", a `| 12 months |` header) and score ranges ("VAS, 0 to 10") as labels, not results.
- `manuwright target --journal` takes the journal name ("The Spine Journal"); `check_abstract` takes a drafts folder with its tables; `bind --help` shows the overrides format; `run` help says the script must be a file in the paper.

### v1.11.17 (261209)

Fixes from the code review of v1.11.14-v1.11.16.
- `manuwright approve` no longer makes the Phase 3 plan gate stale: the gate hash of a Markdown file leaves out the whole approval line (tick, who and when, or the appended line) and trailing blank lines. Ledgers that recorded the plain digest still match an unchanged file.
- `build --draft` in a revision keeps the preview mark (`_DRAFT_REV1_YYMMDD`), and builds from the sections written so far.
- `[AUTHOR TO SUPPLY]` and other `[AUTHOR ...]` placeholders are unresolved placeholders for `manuscript_lint`, as the verifier prompt promised.
- Draft `verify` with tables but unwritten sections reports `crossrefs` BLOCKED, not FAIL.
- The constraint verifier gets the paper's terminology registry (`project.json` `terminology`, else `Style/terminology.md`), not the engine's.
- `citations`, `abbreviations`, `crossrefs` and `coverage` share one folder rule (`harness.paths.section_files`): links are skipped, and a folder with no numbered section (a multi-paper `drafts/`) is a usage error, not a clean pass.
- The `gates` check judges only files the project declares, compares ledger paths as one key and also reads `review/<paper>/gates/`.
- `bind` binds a number that sits alone in one cell before offering parts of composite cells.

### v1.11.16 (261209)

The one-line installers end with a step for the library key: library search and summaries need an OpenRouter key in Obsidian Settings > RefWright > API key (without it references can be added and cited, but the search index is not built). The second end-to-end run hit this.

### v1.11.15 (261209)

Fixes from the second end-to-end run (one-line install, a fresh RefWright library in Obsidian, literature through the library tools, then the paper to a co-author DOCX). `evidence import-obsidian` says whether each summary came from the PMC full text or the PubMed abstract and leaves Claim Strength and Limitations as TODO instead of a line saying the full text was not reviewed (a verifier read that line as missing evidence). `manuwright check` names only the agents not connected to the library. A results column such as `p_raw`, `p_value_holm`, `pvalue_adj` or `P (Holm)` counts as a p-value column. `manuwright citations` and `coverage` take the drafts folder. `doctor` lists `agy`. Verifiers are told that author-only placeholders (`[AUTHOR TO SUPPLY]` for names, affiliations, funding) are not findings, and that an analysis the manuscript labels as post hoc or outside the plan is not a constraint finding (its numbers are still checked).

### v1.11.14 (261209)

Fixes from an end-to-end run (one-line install, then a synthetic cohort paper from literature search to DOCX with Claude Code writing and Codex/Antigravity verifying). `manuwright verify` now reads the gate ledgers: the latest entry of any artifact that is not PASS, or a file changed since its PASS, is a `gates` FAIL (before, a draft with seven FAIL gates verified as PASS). The draft profile checks a paper whose sections are not written yet (plans, tables) and lists the missing ones. The plan gate (`critical-review --role verifier` on `drafts/draft_plan.md`) runs the citation verifier alone; every verifier is told that unwritten sections, approval records, Step 0 and earlier gate records are not findings; an unusable reply is kept as `<model>.unusable.md`; a gate hash ignores the plan's approval tick, so approving after the gate no longer makes it stale. New `manuwright build --draft` (co-author preview, `_DRAFT_` files, never a submission) and `manuwright target --journal <id>`. `manuwright bind` binds each number of a `mean (SD)` cell. A checklist item may be FAIL or BLOCKED (listed as open, not invalid). `abbreviations`/`crossrefs` take a folder and skip structured-abstract labels. The terminology registry no longer forbids "equivalence trial", "non-inferiority trial" or "equivalent" everywhere. `manuwright init` copies the terminology registry and the gate-ledger template into the paper, and the paper's agent rules point to `manuwright` commands instead of `python -m harness`. The prompt hook ignores background task notifications.

### v1.11.13 (261209)

The one-line installers ask which AI the user subscribes to (1 Claude, 2 ChatGPT, 3 Google Gemini; several allowed, Enter = Claude; any other answer is asked again) and install only Claude Code, Codex or Antigravity (`agy`, its official installer), with each tool's VS Code extension and sign-in line. They then update, connect and check only those (`--only`), so an older agent left on the computer cannot stop the run; Codex installs into `~/.local`, and Windows skips Git unless Claude Code is chosen. Independent review needs no setup: with no reviewers chosen, the subscription CLIs on the computer other than the writer's review, Codex with `gpt-6.2-sol` and Antigravity with `gemini-4-neon-high` by default, plus a second model of the same CLI when only one is installed (`gpt-6.2-astra`, `gemini-4-carbon-high`); `run.json` notes reviewers from one company. `critical-review --role verifier` runs the four gate verifiers of `verifier_prompt_templates.md` through them, so Claude can write and Codex or Antigravity verify (Rule 9, `verification_protocol.md` §4; draft gates only). Reviewers nobody chose are named and wait for the author's `--yes`; `--writer` says who wrote the text, and a reviewer's company comes from its model name; the verifier refuses to start without the plan, analysis plan, evidence and a results CSV, adds the project rules itself, and counts a reply without all four verdicts as failed. On Windows the reviewer CLIs run by full path (npm `.cmd` shims) and Antigravity reads its prompt from a file (command-line limit). `check --setup` reads VS Code's own extension list and wants each checked agent's extension; an Antigravity library entry counts only when enabled and pointing at this vault.

### v1.11.12 (261209)

The one-line installers on a computer that already has some of the tools: a Node.js older than 18 (which cannot run RefWright's library bridge) is left in place and a current one is added beside it, and the MCP registration prefers that one (`manuwright obsidian connect`, and RefWright 0.11.11's Connect button); a ManuWright newer than the installer's is kept instead of being downgraded.

### v1.11.11 (261208)

One-line install for first-time users. `install/install.sh` (macOS, tested end to end in an empty home folder) and `install/install.ps1` (Windows, not yet run on a real PC) install uv, Node.js, Claude Code, ManuWright, VS Code with the Claude Code extension, Obsidian with RefWright (a new library vault, MCP on), connect them, and open a first paper folder in VS Code; no administrator password on macOS, safe to rerun. Engine: `obsidian install --new-vault PATH --email ADDR`; the plugin is recognised before its MCP bridge exists; registrations use the absolute `node` and repair a stale one; plugin files come from direct release links (no GitHub API limit); `check --setup`; hooks find `manuwright` without a login shell.

### v1.11.10 (261208)

Fix: `manuwright update` right after a release. v1.11.9's `--refresh-package manuwright` was not enough (PyPI's package index can lag its JSON API by minutes): uv now runs with `--refresh`, and when the PyPI install still fails, the same release is installed from its git tag.

### v1.11.9 (261208)

More fixes from the workshop rehearsal.

- Blind re-review: an answer that points to text already in the manuscript ("reported in the Results; no change needed") can now pass. The packet's `original/` also holds the sections the revision left unchanged, and an anchor may quote them as `original/05_results.md: "..."`; a section that has a revised version must still be quoted from `revised/`.
- `manuwright update` right after a release no longer fails with "no version of manuwright==X.Y.Z": uv refreshes its cached package index for manuwright.

### v1.11.8 (261208)

Fixes found by rehearsing the workshop paper from `init` to revision.

- `verify --profile draft` on a paper from `manuwright init` no longer ends BLOCKED with "No such file or directory: review/result_bindings.json": until `manuwright bind --write` writes it, `result_bindings` is NOT_APPLICABLE in the draft profile and BLOCKED in the others, with that command named.
- `manuwright abstract <body>` checks the paper's abstract (the `abstract` of project.json, else `drafts/02_abstract.md`), not a file of the engine.
- `manuwright abbreviations` no longer reports `EVID` from `[EVID:id]` tags as an undefined abbreviation.
- `manuwright disclose` prints its proposal while the AI-use record has no `disclosure` yet (the proposal is what fills it); `--check` still fails such a record.
- Codex no longer reports "hook returned invalid user prompt submit JSON output": the per-prompt academic-mode reminder starts with plain text instead of `[`.

### v1.11.7 (261207)

Fix: `manuwright status` on a new paper folder no longer ends BLOCKED ("declared artifacts are missing"); it lists the declared sections not written yet as `missing_artifacts` and hashes dependencies once none is missing. `verify`, `packet` and `build` still refuse a manifest with unwritten sections. The Obsidian plugin is called by its current name, RefWright, in `--help`, `obsidian` messages, the manual, the harness guide and the READMEs (the README notes the old name, Academic Paper Citation Manager).

### v1.11.6 (261207)

Documentation: `docs/harness_guide.md` replaces its release-by-release paragraph with "Rules the checks apply", the current rules by topic (paths and links, plan-first hook, plans and approval, numbers, bindings, citations, revision claims, gate ledgers, blind review, state, build, style tools, library, release); version numbers left the section titles. `CLAUDE.md` gains a map of where to look and the engine work rules. The folder layout in `docs/workflow_reference.md` lists the manual and the harness guide.

### v1.11.5 (261207)

Documentation: the user manual (en, ko) lists the single checks (`crossrefs`, `abbreviations`, `abstract`, `coverage`, `response-coverage`, `extract-claims`, `evidence-table`) in section 8 and explains the "passes through a link; use the file itself" message in Troubleshooting.

### v1.11.4 (261207)

Fixes from the cloud review of v1.10.16 to v1.11.3.

- Plan-first hook: a paper without project.json or WORKFLOW.md is still gated when the session is opened above it or in its `drafts/` (the folder with `data/` or `drafts/` below it is the paper); `00_cover_letter.md` and dated notes (`20240501_meeting.md`) are not sections.
- Gate: blocks separated only by blank lines no longer report `phase` twice; a revision gate that names the response letter only as `artifact:` passes the `revision_claims` cross-check again.
- `manuwright bind` keeps hand-written bindings whose `source.file` is spelled `./results/x.csv` or with `\`.
- A moved or renamed paper keeps its analysis environment (an env is refused only when its recorded folder still holds another paper).
- Plans: Korean template prompts are matched word for word; finished bracketed text such as `[주요 비교: A vs B]` is no longer a placeholder.
- `revision-claims` reports a section outside the paper or behind a link as a FAIL instead of a traceback; helper imports no longer grow `sys.path` on every call; one `revision_numbers`.

### v1.11.3 (261206)

Stage 2 of the path consolidation. The rule from now on: a link on a path a tool writes or checks inside the paper (or the library) is refused with "use the real file", never followed case by case.

- `manuwright init` refuses to write through a link (a broken `drafts/draft_plan.md` link no longer creates a file outside the paper); `manuwright env` never writes `requirements.txt` or `environment.lock.txt` through a linked `data/`.
- Library: a Word template is never copied through a linked `templates/`; `library writing add|import` never writes through a link in the library and skips linked source files; a new paper does not register a linked `Style/terminology.md`.
- Obsidian import skips linked notes; `check_style` looks for `style_spec.md` only inside the paper (`Drafts/` too); a semantic review or signoff record counts for the library sync only when it is a file of the paper.
- `compile_response_docx.py` writes to the paper's own `output/[paper2/]revision/REVn/` (not the engine folder); `build` stamps `_REVn_` for `Revision/rev1/` too; `track-changes --project custom.json` reads that manifest.
- `init` recognises a system folder reached through a link (`/etc` -> `/private/etc` on macOS); lint, academic style and claim-strength checks of a folder read `.MD` files too.

### v1.11.2 (261206)

Fixes from the Codex Sol 6.2 and Gemini 4 Neon re-review of v1.11.1.

- Paths: `..` after any link, a file or a missing folder (`a/link/../x.md`) counts as a link everywhere (paths, manifests, gate ledgers, declared plans, `section:`); a link loop is an error on Python 3.13+ too; a `..` in the working folder is kept; a differently cased paper folder on macOS is the paper; Windows junctions are links in every check, not only in file listings.
- Revisions: a letter without a number checks the newest revision; a file name in `section:` is found in the letter's revision folder first; a letter in `drafts/paper2/revision/` uses `drafts/paper2/`; a relative `section:` never looks above the paper; a section path through a link is refused; the revision check, `revision_scope` and the snapshot no longer resolve a linked drafts or revision folder before checking it; the gate's `revision_claims` cross-check finds `Drafts/`.
- Snapshot: every revision folder of every drafts folder the revision checks read (the current one, sub-papers) is hashed, so a new revised section makes earlier reviews stale.
- Manifests: a figure written with `\` or through a link keeps its provenance file from the state file.
- Plans: `approve` and `record-approval` refuse a plan that is or passes through a link; the plan-first hook gates only scripts in the paper's own `data/` (as `manuwright run`); `manuwright run` and gate checks report a link loop instead of crashing.
- Blind review: a failed rebuild (a file that is not UTF-8) leaves the earlier packet whole; `check` refuses a linked packet folder.
- The edit lint reads a linked section as the section and paper it is written as; `journal fit` reads `\` artifact paths and never counts tables through a linked `drafts/`.

### v1.11.1 (261206)

Fixes from the Codex Sol 6.2 and Gemini 4 Neon reviews of v1.11.0.

- `manuwright init --refresh-rules` crashed in an installed copy (`No module named 'harness'`); fixed.
- Paths: `..` after a link is followed as the operating system does (it could slip past the plan-first hook, `manuwright run`, bindings and the blind packet); a manifest path whose `..` leads elsewhere than written is an error; link loops are errors; an alias of the paper folder itself is the paper; written paths keep `C:/` and `//server/share/`; case-only duplicates and linked drafts folders are errors for revision files; an identical `.bak` is kept rather than rewritten; Windows junctions are skipped like links.
- Plans: the hook and `manuwright run` share one plan rule. A renamed manifest plan replaces `data/analysis_plan.md` for the paper's own scripts; `data/paper2/data/x.py` uses paper2's plan; without project.json the working folder bounds the paper; a plan or its folder reached through a link is refused in both; plan names written with `\` are read.
- Strict writing mode and the edit lint judge the real target of a link and only the paper's own `drafts/`.
- Revisions: a letter in `drafts/revision/` reads `drafts/`; the numbered copy wins over an old copy next to the letter; `section:` paths with `\`, any case, and links refused; a revised figure needs a response; a letter without a number puts every revision folder in the snapshot.
- Manifests: the state file may not be where reference metadata or figure provenance will be written; a file behind a linked folder is recorded under both names; `harness packet` no longer lists a declared link as omitted.
- Blind review: every input is read before anything is cleared; only files an earlier packet built are cleared; `check` reports a link or a linked `packet.json` as a FAIL instead of crashing.

### v1.11.0 (261206)

One module for every path rule, after a whole-code path audit (Codex Sol 6.2, Gemini 4 Neon) of v1.10.19. Four review rounds had found new variants of the same bugs in the many copies of these rules.

- New `harness/paths.py`, used by the hooks, harness, checkers and CLI: one spelling for written paths, where a path is asked for and where it really is, position below the paper folder in any case, files confined to the paper with no link on the way, revision folders and section files in any case (a linked one is an error), regular files of a suffix in any case, backups never through a link.
- Plan-first hook and `manuwright run`: judge both the written and the real target (links to drafts/ or to another paper's script), only folders below the paper (a paper under `~/data/` is not in data/), `Drafts/`, `DATA/`, `.MD` too; `run` uses the plan next to the script as the hook does.
- Revisions: revision artifacts recognized by declared and real path (`./`, links, any case); sub-paper files compared with their own folder; a folder named drafts or revision above the paper ignored; a letter without a number checked against the newest revision on disk.
- Snapshot keys use `/` on every OS (Windows reviews recorded before become stale once); `.CSV`/`.MD` included; a declared link records both names. The state file may not be any input.
- Plans, approval receipts, reference metadata and figure provenance never read through a link. `abstract` uses the validated manifest's `numeric_allow`; `numeric_allow` and gate ledgers accept `\` and `..` spellings; bindings refuse a link anywhere on the way.
- Blind review: no link inside the packet, an earlier letter is never a baseline, folders it did not build are never cleared; `/tmp` and `/private/tmp` spellings are one folder.
- Writes: `.bak` files (bindings, journal list) never through a link; `style edits --apply` never writes a linked library registry; `journal fit` never reads a linked section into the external reviewer packet.

### v1.10.19 (261206)

Fixes from a fourth review (Codex Sol 6.2, Gemini 4 Neon) of the v1.10.18 changes.

- `manuwright run`: a script reached through a linked folder is judged by the plan of the path it was asked for as well as the file it leads to.
- Revision claims: a linked `revision`/`REV<n>` folder is never used; a revised section named without an extension is found in a differently cased folder; a folder named revision/REVn above the paper no longer counts; quoted text with `**emphasis**` is compared without the marks. `revision_scope` judges a sub-paper's first draft against its own revision folders. The snapshot keys files by their path in the paper and also records where a link leads.
- Numbers: censored cells use the same p label grammar as the text (`**P** for trend <0.05`).
- Blind review refuses a link anywhere on the way to its inputs or packet folder; an upper-case `.MD` letter is checked for leaks.
- `manuwright approve` replaces only notes it wrote itself and keeps other text on the line; an old multi-line quote is found through its receipt.
- Plans: indexing in inline code (`결과[변수]`) is not a placeholder. Obsidian inline author lists with a comment or an empty item. A linked library folder is not read. Docs: a gate passes with `--verify-hash response=` in place of a `response:` line.

### v1.10.18 (261206)

Fixes from a third review (Codex Sol 6.2, Gemini 4 Neon) of the v1.10.17 changes.

- `manuwright approve`: the author's words go into the receipt (`quote`), not the plan, so an approved plan passes the hook and verify and can be approved again; the rest of the approval line stays.
- `manuwright run`: the plans of both a link and the file it leads to apply; the checked file is the one that runs.
- Plans: a placeholder right after Korean text is found; double-backtick inline code is read as code.
- Numbers: `p for trend <0.05` in a cell is censored; values over 28 digits no longer slip through float rounding.
- Revision claims: a letter named `..._REV2.md` outside `revision/REVn/` uses the paper's own folder; abbreviations keep sentences whole in any case ("et al." ends one only before a capital); deletions need `type: deletion`; linked or differently cased revision folders are handled; snapshot keys are resolved paths; `revision_scope` checks each paper's own folders.
- Blind review refuses a linked packet folder, skips a linked earlier revision and pairs files in any case. `library note` never prints a linked notes file. Obsidian unquoted inline authors; Bookshelf book authors without a Type. The release workflow stops when it cannot read the tags.

### v1.10.17 (261206)

Fixes from a re-review of the v1.10.16 follow-up (Codex Sol 6.2, Gemini 4 Neon).

- `manuwright run`: a single-paper script always uses the manifest's plan (`data/py/analysis_plan.md` no longer replaces it); a linked script is judged by where it sits and refused if it leads outside the paper.
- Numbers: p values and censored bounds compare written decimals; no float rounding past 15 digits; `0%` never matches a nonzero result; `<5 to 5` censors only the first 5; malformed cells do not crash verify.
- Plans: inline code is read in one scan (a literal `` `<!--` `` hides nothing); `df['var']` and footnotes are not placeholders; "after [N]명" is; re-approval replaces the old note and accepts any quote.
- Revision claims: sentences beside a deletion count only for a deletion claim (`type: deletion`); "et al." and similar abbreviations do not split a sentence; a letter outside `revision/REVn/` uses the revised file's revision and paper folder; earlier revision folders are found in any case; the snapshot hashes the files each claim is compared with.
- Gate: a response hash without `response:` fails. No writes through links for backups, library notes, the library profile folder and blind-review output; blind review finds section files in any case. Obsidian inline and single-string authors; Bookshelf chapters never list editors as authors.
- Release workflow: a failed lookup of main stops the job instead of skipping the release; a moved tag is refreshed.

### v1.10.16 (261206)

Fixes from independent reviews of v1.10.15 (Codex Astra 6.2, Gemini 4 Carbon).

- Plans and approvals: one placeholder rule for the hook, `manuwright approve` and verify; `[EVID:vargas_2020]` no longer blocks a finished plan, while the template's own bracketed prompts and empty template tables do. A tick placed after an inline comment or code span is not an approval, `- []` counts as unticked, and `approve` ticks every open approval line.
- Multi-paper analysis: a script under `data/<paper>/` needs that paper's own analysis plan (hook and `manuwright run`); an analysis environment belongs to one paper folder. The hook also gates `1_x.md`, `10_x.md`, `main_results.md` and `manuscript.md`.
- Manifest: the default `review/state.json` may not be an input; `*_not_applicable` needs a written reason; reviewer comments or revision artifacts require both `response` and `comments`; engine pins compare padded versions.
- Numbers: censored cells (`<0.1`, `<5`) no longer support an exact value; values compare as printed decimals; rounding to 0 or a sub-1 value to a count does not match; huge or tiny values do not crash verify; `P for trend`, `p_trend` and short `|-|-|` table separators are recognized.
- Revision: changes hidden in HTML comments are not revisions; a claimed change must be in an added or changed sentence; lowercase `[change]` blocks and HTML comments never reach the response letter DOCX.
- Blind review: a verdict that judged the text needs a quoted anchor; unnumbered sections are packeted; a rebuilt, changed packet moves the old verdicts aside; links are never copied.
- Gate: duplicate keys in one block fail; ledger paths outside the paper are refused without hashing; `revision_claims` is bound to the response letter, so the Phase 8 template command passes.
- Submission check: inline code, the AI disclosure text and tracked-changes tables are found before signoff.
- Privacy: library sync and rule refresh never write or read through symbolic links; a new paper's `.gitignore` keeps the author profile, private style anchors, patient-level data and `.env` out of git; the agent rules say so too.
- Smaller fixes: reference pages (`1-10`, `1-105`), Springer references without pages, doubled DOI prefixes; cross-reference range order and long supplement labels; `style preserve` keeps exponents, inequality signs and plural labels; learned edit rules without punctuation; `--project=PATH`; `--only`/`--to` without a value; Obsidian string authors; PubMed Bookshelf records; claim extraction skips comments; analysis plan template has a Missing Data section.
- Release workflow: only the commit main points at is tagged (one run at a time), and the distribution is built in a job without the PyPI token.
- Code review of this change (Codex Sol 6.2, Gemini 4 Neon): template prompts in inline code count as placeholders and `record-approval` refuses them; `approve` keeps a comment opened on the approval line; `manuwright run` uses the script's own plan and resolves it from the paper folder; numbers compare with the exact cell text, keep `<=` apart from `<`, and accept `0.00` and `1%`; pure deletions and quoted multi-sentence revisions pass, every expected term must be in the change; a letter outside `revision/REVn/` is compared with the previous revision; blind review never clears a folder holding an input; the gate checks a recorded response hash; the AI disclosure goes through the tracked-changes check; more symlink cases, Bookshelf years, Obsidian string authors; the release workflow narrows its permissions.

### v1.10.15 (261126)

- `verify --profile submission` has a new `docx_build` check: the Word style, code/math/images and ragged tables in any section, table or supplement, and table or figure file names without a number are found before signoff, so `manuwright build` no longer stops after a passing submission check.
- Release workflow: rerunning after only the PyPI job failed publishes again (files PyPI already has are skipped).

### v1.10.14 (261126)

Fixes from a code review of v1.10.9-v1.10.13 and a second independent review (Gemini 4 Carbon).

- Numbers: a year-sized integer is checked as a count unless its context makes it a date. "Total enrollment was 2024.", "| Total | 2024 |", "2024 MRI-confirmed patients", "In Korea, 2024 patients" and "in 2019 patients" are checked; "in 2018–2022", "a 2020 meta-analysis", "Smith et al., 2020", "Smith (2020)", "the 2016 WHO classification" and "2021/03/12" are not. A unary en dash ("–2.5") is a minus. "Tables 1 and 2" and "Figures 1–3" are structure. "*p value* < 0.05", "Adjusted *P* value" and "P for trend" are p values.
- Plan approval: one rule everywhere. A tick inside an HTML comment (also unclosed), a ``` or ~~~ fence or inline code is not an approval, nor is a tick beside an unticked approval line; `[ x ]` counts in the hook, verify and approve alike. `manuwright approve` never ticks an example box inside a comment. `manuwright run` checks a renamed analysis plan as an analysis plan.
- The plan-first hook covers scripts at any depth under `data/` and R Markdown/Quarto files, uses the nearest approved analysis plan up to `data/`, gates only files named after a section (`drafts/results.md`, not `drafts/table_2_results.md` or `drafts/discussion_notes.md`), and ignores a folder named drafts above the paper. Strict style and the lint hook read dot-segment paths correctly. In a Codex session the session, prompt and subagent hooks run in a template checkout too.
- `state` may not be a review receipt, an approval receipt, a dependency or a review source (verify would overwrite it).
- Revision claims: multi-paper layouts resolve project-relative section paths, verify and gate pass the paper's drafts folder, and a paper without drafts/ cannot read files outside itself.
- Build: output name collisions are found when the project is loaded, before any review; commented-out citations are neither checked nor numbered (they shifted the printed reference numbers); "(EVID:id)" fails as malformed; the response letter's references skip its [CHANGE] blocks.
- Cross-references: "As shown in Table 1, 12 patients" and "In Figure 2, 30-day mortality" cite Table 1 and Figure 2 only; "Extended Data" and "Supplemental Digital Content" mentions are supplementary.
- Response coverage: Markdown-heading letters ("# Reviewer 1", "### Comment 2") are parsed entry by entry.
- Gate: `round` must be 1 or more; an artifact hash recorded without `artifact:` fails. Blind review: anchor quotes must stay in revised/, an upgraded verdict needs a checkable quote, emphasis is ignored when matching, and `--revised .` overlays earlier revisions.
- `manuwright update` finds the newest release on PyPI (git is optional) and refuses a flag where a version belongs (`--to --no-agents`). `manuwright bind` applies the CSV symlink, duplicate-column and typographic-sign rules of the validator.
- `style preserve` reads "1,250" as one number and "<=", ">=" as comparators; multi-line HTML comments are not checked as prose. Paragraph flow keeps one-sentence aim and conclusion paragraphs, removes headings, comments and code first, and no longer reads "is a" as background; `style flow` finds the paper's learned style from drafts/. The engine's harness is imported ahead of the current folder in `engine_api`; a cancelled manual release never publishes.

### v1.10.13 (261126)

- `manuwright gate --max-round` accepts only 1 or more. `--max-round 0` used to switch the Rule 9 round limit off silently, so `round: 5` passed; it now stops with a usage error (exit 2).

### v1.10.12 (261126)

Learn the logical structure of your papers, not only their words.

- `manuwright style learn` records, per section, the usual order of paragraph moves in your corpus (Introduction: background, gap, aim; Methods: design, participants, intervention, outcomes, statistics; Results: participants, primary, secondary, subgroup, safety; Discussion: principal finding, comparison, mechanism, strength, limitation, implication, conclusion) and how many papers keep that order. The section card shows it next to sentence length, phrases and model paragraphs.
- `manuwright style flow <file>` lists a draft's paragraph moves and reports missing moves and pairs out of the learned order (the core order when no corpus was learned). Advisory: moves are found from word cues, and no gate uses them.

### v1.10.11 (261126)

The remaining findings of the independent reviews.

- Revision claims: the drafts folder comes from the innermost `revision/REV<n>/`, otherwise `drafts/` of the current folder; the engine's own template drafts are never the baseline, and no section outside the paper is read.
- Gate ledgers: a recorded artifact hash is always checked (no `--verify-hash` needed); a non-numeric `round` fails; a live numbers cross-check needs an existing results folder.
- Build: two declared files that would produce the same output (`supp_table_1.md` and `supplementary_table_1.md`) stop the build instead of one replacing the other; the submission bibliography check covers the response letter, so a build no longer fails after a PASS.
- Cross-references: "Supplementary Table 2" is not main Table 2; "Table 2-1" counts both numbers; huge ranges are capped.
- `style preserve`: the same numbers and citations in a different order (group values swapped) are reported for review (exit 1).
- Blind re-review: the packet includes revised tables and supplements, REV2 is compared with the REV1 text, a PARTIALLY->FULLY upgrade needs `final_anchor`, and a quoted anchor must be in that revised file.
- Bindings read each CSV and manuscript once and refuse duplicate CSV column names.
- `manuwright update` installs from PyPI (`manuwright==X.Y.Z`) when PyPI has the release, so git is no longer needed; the git tag stays the fallback.
- Release workflow: a manual PyPI run accepts only a vX.Y.Z tag of that version; a rerun after a failed release step finishes the release for the same commit; a failed tag job never publishes.
- Session library sync does not pull into a paper with review or signoff records (it would make them stale).
- The lint hook reads every file of a Codex patch; `lint` ignores multi-line HTML comments and code fences and uses the terminology registry named in project.json; response coverage reads Markdown headings ("# Reviewer 1"); a value flag without a value (`update --to`) prints usage; `style --help` lists every subcommand.
- Hook launcher: python3 first on macOS/Linux (py only on Windows); `claude -p` reviews run in an empty folder, not the paper; Obsidian citekeys become valid Evidence IDs and the references folder stays inside the vault.

### v1.10.10 (261126)

Plan-first and approval records can no longer be bypassed by path or wording (independent reviews, second part).

- Plan-first hook: unnumbered section files (`drafts/results.md`), dot segments (`drafts/revision/../05_results.md`), R scripts, notebooks and scripts directly in `data/` now need the approved plan. A folder named `revision` above the paper no longer exempts it; only `drafts/.../revision/` does. A ticked approval inside an HTML comment or code fence is not an approval.
- `manuwright run` refuses to run an analysis script until the analysis plan is complete and approved (same check as the hook).
- In a template checkout the installed hook skipped every event, so Codex `apply_patch` was never gated; it now skips only the Write/Edit/MultiEdit events that the template's own Claude hooks handle.
- The installed `manuwright verify` always imports the engine's own harness, never a `harness/` folder in the paper folder.
- `paper_id` must be a plain name: an absolute or `..` value can no longer pick a Python outside `~/.manuwright/envs/`.
- Result bindings must point at a regular CSV inside the results directory; a CSV symlinked from outside results/ is not a number source.
- A `state` path that is also a manuscript or other input is refused (verify used to overwrite it).
- Blank or non-text reviewer, approver and decision reference fields fail.
- `journal fit` no longer reads project.json paths outside the paper folder (they could reach the review packet).
- The Codex composer icon is included in the PyPI wheel and sdist.

### v1.10.9 (261126)

Checks that could pass a wrong manuscript (found by two independent reviews).

- Numbers: a typographic minus (−) and ≤/≥ now count, so "−2.5" no longer matches 2.5 and "p ≤ 2.5" is read as a p value. "P value <", "*p*-value <" and a "*P*-value" table header are p values too, so a CSV p of 0.054 cannot support "P value < 0.05".
- Numbers: a line that starts with "Table 1" or "Figure 2" now has its other numbers checked ("Table 1 summarizes 876 patients"). A year-sized integer is a year only in date context: "We enrolled 2024 patients", "2,048 patients" and "n = 2019" are checked; "in 2019 at", "between 2015 and 2020" and "the 2019 guideline" stay exempt. Slash dates need a four-digit year, so "15/28/12" is a count. Existing bindings may need `manuwright bind` again because more numbers are now tokens.
- Citations: "[evid:x]", "[EVID :x]", an opener never closed on its line ("[EVID:x.") and a tag broken across a line now fail as malformed instead of counting as zero citations.
- Gate ledgers: status PASS beside any recorded check other than PASS or N/A fails, whichever checks the command names.
- `manuwright <command> --help` prints usage and stops for init, update, env, run, setup, agents, config and the other built-in commands (init --help created a "--help" folder; update --help ran an update). `verify --help` and the other profiles no longer need a paper folder.

### v1.10.8 (261107)

PyPI page.

- The PyPI project page now shows the author, keywords, classifiers and links to the repository, manual, changelog and issues.
- Relative links and images in the README point at GitHub on PyPI (build-time rewrite with hatch-fancy-pypi-readme; the README itself is unchanged).

### v1.10.7 (261107)

Install from PyPI.

- ManuWright is on PyPI: `uv tool install manuwright` or `pip install manuwright`. The READMEs and the manual lead with it; a pinned git tag still works. `manuwright update` keeps installing the newest release tag either way.
- The release workflow publishes each new release to PyPI (publish action v1.14.3, which reads core metadata 2.5).

### v1.10.6 (261107)

Listing readiness.

- Optional PyPI publishing in the release workflow (trusted publishing, no stored token); it stays off until the owner sets the repository variable `PYPI_PUBLISH` after registering the pending publisher on pypi.org. `manuwright update` still installs from git tags.
- GitHub Actions pinned to commit SHAs; the tests workflow runs with read-only permissions.
- `SECURITY.md` with private vulnerability reporting; `requirements-lock.txt` pins the test dependencies.

### v1.10.5 (261107)

Licence and citation files.

- `LICENSE` with the full CC BY 4.0 text (the README already named the licence); the package metadata now declares `CC-BY-4.0`.
- `CITATION.cff`, so GitHub shows "Cite this repository" and archives such as Zenodo pick up the author and title.
- Repository topics for discovery, including `gemini-cli-extension` for the Gemini CLI extension gallery.

### v1.10.4 (261104)

AI-use disclosure, designed and reviewed with Codex (gpt-6.1-sol), following the Elsevier generative AI policy (June 2026; publisher of The Lancet) and ICMJE.

- `manuwright disclose` proposes wording from the `ai_usage` record for the author to review: the declaration (Elsevier template), a Methods sentence for each research use and a caption note for each AI-assisted explanatory figure. It writes nothing. `--check` checks the record's structure, prompt-log paths and figure paths.
- `ai_usage` tool entries may carry `use` (writing, references, research, figure, grammar), `purpose`, `version`, `developer`, `prompts` and `figures`. Old records stay valid. Grammar-only use needs no disclosure; `used: false` with tools or a disclosure fails; prompt logs must be listed under `dependencies` and are not copied into the build, nor into the packet unless selected in `review_sources`.
- Build places the declaration immediately before the references (it was after them), under "Declaration of generative AI and AI-assisted technologies in the manuscript preparation process".
- Manual v2.9.3, harness guide v1.5.3, `docs/ai_usage.example.json`, READMEs.

### v1.10.3 (261104)

Figure fixes from Codex (gpt-6.1-sol) review of v1.10.2.

- Log axes: every view now gets 2 to 7 ticks inside it, 1 kept when visible, and labels precise enough that different ticks never read the same (a 1.0001-1.0009 interval no longer shows five ticks labelled 1; views under a decade or across 20 decades are labelled).
- NEJM forest plots draw no grid, so the dashed null line stays visible; the null line sits above any grid.
- Line charts use a 1.2 pt connecting line in every preset.
- A non-text `figure_style.preset` is a configuration error (exit 2), not a crash.
- Manual v2.9.2 and harness guide v1.5.2 note that figures drawn with v1.10.1 need a redraw.

### v1.10.2 (261103)

Figure presets.

- `"figure_style": {"preset": ...}` picks the look of `manuwright figure`: `prism` (new default: bold axes set slightly apart, coloured bars with black outlines), `nejm` (thin axes, light grid, muted colours) or `grey` (a greyscale preset). Presets change colours and lines only, never the plotted values. Figures drawn with v1.10.1 report `figure_style changed` until redrawn.
- Log axes label more ticks (0.5, 0.75, 1, 1.5, 2 ...), so a narrow interval no longer shows a single tick.
- Manual v2.9.1, harness guide v1.5.1.

### v1.10.1 (261103)

Figures drawn from the results, designed and reviewed with Codex (gpt-6.1-sol).

- `manuwright figure SPEC.json` draws a forest plot, bar chart or line chart from one results CSV, at the size, resolution and font in `"figure_style"` (defaults 85/174 mm, 600 dpi, Arial 8 pt), as TIFF (LZW), PNG, PDF or EPS. Only CSV values are plotted; annotations print a CSV column as written. A provenance file records the spec, CSV and image hashes and the plotted rows.
- `verify` checks listed figures: a changed CSV, spec, figure style or image fails; a figure not drawn from results needs a reason in `"figures_unbound"` for revision and submission. `manuwright figure --check` needs no matplotlib.
- Specs and provenance files in a figures folder no longer count as figures in the cross-reference inventory.
- Manual v2.9.0, harness guide v1.5.0, READMEs.

### v1.10.0 (261102)

Four things a clinician writing a real paper used to do by hand, designed and reviewed with Codex (gpt-6.1-sol), plus the fixes from the review of v1.9.4-v1.9.11.

- `manuwright bind` proposes `review/result_bindings.json`: each number bound to the one CSV cell that holds it; numbers in several cells are listed with a best guess and settled by an override with a few words of the line; the time point, population, comparison and unit come from per-table defaults in `review/bindings_overrides.json`, never invented. `--write` keeps unchanged sections' bindings and declares the file.
- `numeric_allow` in project.json exempts a phrase, not a file: only the number inside "12 months" or "Python 3.12" is skipped, each with a reason; `verify` reports the count and fails on an entry that matches nothing.
- Tracked revisions: with `"tracked_baseline"` (the submitted build's manuscript_*.md) `build` also writes `manuscript_REVn_..._tracked.docx` (Word revisions; Accept all = revision, Reject all = submitted text). `manuwright track-changes OLD.md NEW.md -o OUT.docx` for any pair. Tables are not tracked.
- P value notation follows the target journal: AMA-based presets (ama, jns-spine, gsj) want `P = .02`, the others `P = 0.02`.
- Manual v2.8.0, harness guide v1.4.0, READMEs.

Fixes from two independent reviews of v1.9.4-v1.9.11 (Claude and Codex gpt-6.1-sol), merged after discussion.

- Setup asks before saving the reviewers it recommends, and says where the draft goes (each agent's provider; OpenRouter's listed models). A reviewer list you emptied (review off) stays off unless you type y.
- Windows update window: if ManuWright is still running after the wait, nothing is installed (uv would delete the environment and fail on locked files); `--no-agents` now skips the refresh there too.
- `journal list --build` never replaces an existing list without `--replace`; backups of the list and of wording registries are never overwritten (an older, different copy gets a dated name).
- Reference PMIDs go to NCBI for field detection only with your yes (terminal or setup question, or `--send-pmids`), and inside a paper only that paper's references are read. `journal fit`/`suggest` print the title-derived search terms before searching.
- `journal fit` measures and reviews the sections and tables `project.json` declares (multi-paper and revision layouts), and stops before any search or review when no manuscript is found.
- Library sync: a new wording rule goes into the synced table itself (text after the table no longer hides it or makes it repeat each session); a terminology file outside the paper folder is not written.
- PubMed requests time out after 30 seconds; a ranking page with different line breaks or a relative form address is read correctly; an empty PubMed reply no longer crashes `journal profile`.
- "CONSORT에 맞는지" and other reporting guidelines, reference styles and checklists no longer start a journal-fit review.
- `journal profile "The Spine Journal"` and `journal fit "The Spine Journal"` find the same profile (aliases kept in the library).
- Manual v2.7.2.

- `assets/logo.svg` and `assets/logo-dark.svg`: vector versions of the logo mark (for light and dark backgrounds).

### v1.9.11 (261102)

The journal list builds itself on your computer.

- `manuwright journal list --build` searches the public SCIE ranking site once (newest year) and finds your field itself: it reads the PMIDs in your papers' `evidence.md` and their target journals, takes the main JCR categories of those journals and, for a broad category (Surgery, Clinical Neurology), keeps only titles with the words your journals share. It keeps the top 50% of each category and looks up each NLM abbreviation in the NLM Catalog (cached).
- Or set it yourself: `--preset ortho-neuro|ortho|neurosurgery`; `--category "SURGERY:neurosurg,spine"` (any category, optional title words); `--exclude`, `--group "Spine=spine,spinal"`, `--top 25`; `--categories neuro` lists category names; `--add`/`--remove` change one journal. The settings are saved in the list, so the next `--build` repeats them; the earlier list stays as `list.md.bak`; `--from-html` uses a saved result page.
- The list is in the library, so every paper uses it, including the ones `manuwright init` makes later; `init` says whether you have one. `manuwright setup` offers to build it once (Enter detects your field, `-` skips), and `manuwright check` shows it.
- The ranking data is fetched on each user's computer and never shipped with ManuWright.
- Manual v2.7.1, critical review protocol v1.2.1, READMEs.

### v1.9.10 (261102)

Journal fit review and journal suggestions; setup picks the reviewers itself.

- `manuwright journal fit [journal]` checks the paper against one journal (default: the one set with `manuwright target`): how many articles on this topic the journal published in the last 5 years, with the recent titles; the manuscript against the limits in the journal's profile (abstract and main-text words, references, tables and figures; OVER flagged); then your saved reviewers judge it as that journal's editor (scope fit, article type, overlap with its recent papers, requirements, what the editor would ask for; FIT / BORDERLINE / NOT A FIT). `--no-review` stops before the reviewers.
- `manuwright journal suggest` ranks the journals that published the most similar papers (counts, share, latest year) and marks the ones in your `profile/journals.md`; `--review` has the reviewers rank the fit. Impact factors are not used.
- `manuwright journal list --import <file>` keeps your own journal list (group, category, category percentile) in `~/.manuwright/library/journals/list.md`, on this computer only; `suggest --mine` counts the topic in every listed journal and ranks only those, and `fit`/`suggest` show where a journal sits in the list.
- `manuwright journal profile <journal> --url <page>` keeps a journal's aims and scope, article types, limits and requirements in `~/.manuwright/library/journals/`, for every paper. The agent reads the official page and fills it; it counts as verified only when the author confirms.
- In chat, "Spine J 에 맞는지 봐줘", "어느 저널에 투고할까?" or "is it a fit for Spine J?" in a paper folder start this. New `/journal-review` command and `journal` reviewer role. Only the search terms go to PubMed; the manuscript goes only to your chosen reviewers.
- `manuwright setup` no longer asks you to pick reviewers. Claude writes; Codex and Antigravity review on your subscription when installed (the Muse CLI too); the newest mid-price DeepSeek, Qwen and Meta Muse models review on opencode Go when it offers them, otherwise on OpenRouter (deepseek-v4-pro-0813, qwen3.7-plus, muse-spark-1.3: about $0.08 a review for the three). A later run keeps reviewers you changed unless you accept the new set; `manuwright setup --custom` keeps the menus.
- `manuwright check` and `setup` no longer tell Windows users to install with a printed line: since v1.9.7 `manuwright update` installs the release itself.
- Manual v2.7.0 (9c Journal fit, setup), critical review protocol v1.2.0 (section 6), workflow reference v1.2.0, harness guide v1.3.4, READMEs.

### v1.9.9 (261021)

`manuwright init` explains a folder it cannot use, and setup offers the agent reviewers it finds on this computer.

- `init` refuses to create a paper inside a system folder (Windows, Program Files, /usr, /System, ...). An administrator PowerShell starts in `C:\Windows\System32`, so `manuwright init my-paper` there would land in it; the message says to `cd ~\Documents` first or give a full path.
- A folder that cannot be created (access denied, missing drive) gives a short message with the same advice, not a traceback.
- `manuwright setup` looks for the agent reviewers on this computer and offers only the ones it finds (others are named as not found). For each one picked it asks which model to run, from what that CLI reports: Claude Code's aliases (opus, sonnet, haiku), the models `agy models` lists, the Codex default in `~/.codex/config.toml` (Codex has no list command), the CLI's own default, or a typed id. Saved as `review.<agent>-model`; `manuwright models` lists the same.
- Manual v2.6.5: section 2 says to run `init` in your own folder, plus a troubleshooting row; setup describes the agent reviewer search.

### v1.9.8 (261021)

The product name is written ManuWright.

- The READMEs, manuals, guides, skill descriptions, agent rules, plugin display names and CLI messages now say ManuWright (`ManuWright 1.9.8` from `--version`).
- The command and everything you type stay lowercase: `manuwright update`, `pip`/`uv` package `manuwright`, `~/.manuwright`, and the plugin and skill ids.
- The agent rule text changed (its title), so paper rule files refresh once; files you wrote or edited are kept as before.
- Manual v2.6.4, harness guide v1.3.3, AGENTS.md naming note.

### v1.9.7 (261010)

Windows: `manuwright update` finishes the update itself; no line to paste.

- On Windows (uv install) `manuwright update` opens a PowerShell window. The window waits until no manuwright process is running, installs the new version, then runs `manuwright agents update` and `manuwright init --refresh-rules --all --auto`. If manuwright is still running after 5 seconds, the window asks you to close Claude Code or Codex sessions. If the install fails, the window shows the line to run.
- If no window can open, `update` prints the one-line command as before. Automatic updates (`--auto`) on Windows only say that a new version is available; they never open a window during a session.
- Updating from v1.9.6 or earlier still prints the line once, because the old version runs that update.
- Manual v2.6.3, READMEs.

### v1.9.6 (261010)

Automatic agent-rule refresh made safe (code review fixes).

- A rule file is replaced automatically only when it is an unedited copy of a version manuwright shipped, matched by content hash (`docs/agent_bootstrap.sha256`, Windows line endings and BOM ignored). A file you wrote, a manuwright copy you added lines to, a file that is not UTF-8 and a file written by a newer manuwright are kept. Before, every file with the manuwright header was replaced, so additions to it were lost at the next session start.
- Automatic refreshes no longer recreate a rule file you deleted and leave alone a paper whose `project.json` pins another engine version.
- One unreadable paper folder no longer stops the refresh of the others; `manuwright check` counts only papers with an unedited old copy, and its fix is `manuwright init --refresh-rules --all --auto`.
- `.bak` copies are byte-for-byte; an earlier, different `.bak` is kept under a dated name. New paper folders ignore `*.bak` in git.
- `manuwright update --no-agents` now skips the paper rule refresh too. `projects.json` is written atomically and never replaced when it cannot be read. The session hook uses the same code as the command.
- Manual v2.6.2, harness guide v1.3.2, READMEs.

### v1.9.5 (261010)

Agent rules update themselves; no separate step after `manuwright update`, on Windows too.

- `manuwright update` refreshes the agent rules of every registered paper without asking (`init --refresh-rules --all --auto`).
- Opening a paper folder in Claude Code or Codex refreshes that paper's rules at session start and registers the paper. This covers Windows, where `update` only prints an install line, and papers never registered.
- Automatic refreshes replace only rule files manuwright wrote (old copies kept as .bak); a CLAUDE.md the author wrote is left alone and reported. `manuwright init --refresh-rules` in that folder still replaces it on request.
- The Windows line now reads `uv tool install --force ...; if ($?) { manuwright agents update; manuwright init --refresh-rules --all --auto }`.
- Manual v2.6.1, harness guide v1.3.1, READMEs.

### v1.9.4 (261010)

Personal library as memory: what you teach a paper reaches every paper, additions only.

- In chat: "from now on use X, not Y", "remember ...", "add Dr Kim as a co-author", "her affiliation changed", "sync my library" give the agent a memory instruction (paper folders only): `manuwright library term --prefer X --avoid Y` keeps a wording rule in the library and the paper; `manuwright library note "..." --topic journal|reviewer|writing|method|other` keeps a lesson in `library/notes.md`, shown at every session start in a paper folder; one person's author details are edited line by line in the library team profile and the paper's `profile/authors.md`, after showing the change.
- `manuwright library sync` shows the difference between a paper and the library; `--pull` / `--push` add the missing wording rules, style anchors, style spec and team profile. Nothing is overwritten or deleted, a changed file keeps `.bak`, and a conflicting rule or a differing file is reported for the author to decide.
- Automatic: rules approved with `style edits --apply` also go to the library, and opening a session in a paper folder pulls the library's new items into it (`manuwright config set library-sync auto|ask|off`). The engine template checkout is never synced. `manuwright check` shows a Library sync row.
- Fix: `style edits --apply` wrote a registry holding only the learned rules that project.json did not name, so the lint never read it; it now writes the paper's declared registry, seeded from the engine's vocabulary, and declares it.
- Agent rules changed (AGENTS/CLAUDE/GEMINI.md): run `manuwright init --refresh-rules --all` after updating. Manual v2.6.0 (library memory section), harness guide v1.3.0.

### v1.9.3 (261007)

Fixes from a code review and a synthetic end-to-end run (new paper folder, synthetic data, real PubMed search, every stage up to the DOCX build).

- `style preserve` now catches a changed sign (-1.2 -> 1.2), comparator (>=65 -> <65) and a capital-P p value (P < .001 -> P > .001); italics, P/p and the minus glyph still count as formatting.
- `claim-strength` grades a hard-wrapped sentence as one sentence, a hedge in one clause no longer softens a claim in another ("could not be shown to cause harm, but it prevented fractures" is causal), and a folder skips the plan files.
- `search audit` fails an entry whose DOI PubMed does not know (a made-up DOI no longer passes silently) and lists entries with neither PMID nor DOI as unchecked.
- `style edits` run again keeps the rules already ticked or approved in chat in `Style/pending_style_rules.md`.
- `init --refresh-rules` leaves a template checkout alone (its AGENTS.md and GEMINI.md were replaced).
- `academic_style.py check` accepts a folder.
- A forbidden term no longer matches inside a hyphenated compound: forbidding "MIS" flags "the MIS group", not "MIS-TLIF".
- Superscript journals: the marker follows the period or comma with no space before it ("analyses.^1,2^").
- Letter-blind re-review: a response letter under another name ("08_reply_to_reviewers.md") or one that answers comments point by point ("Response: ...") stays out of the packet, and `blind-review check` fails when a packet file was changed, removed or added after the packet was built.
- p values: capital *P* is accepted as well as *p* (Spine, JAMA and others use it); follow the target journal and use one form throughout (writing_guide v0.6.1).

### v1.9.2 (261007)

- Manual (v2.5.1, ko and en): six new terminal images from a second run with v1.9.1 in a new paper folder: the section card that "서론 써줘" brings, the prose check after an edit, the strict-mode block, the overclaim check, the letter-blind re-review (a verdict raised only because of the letter fails, then PASS) and the response checks. They replace the matching text blocks.
- Fix: a must-fix word inside a "consider" tail clause (", showcasing the realm ...") was hidden by the weaker finding, so strict mode did not block it. Must-fix rules now match first, and overlapping text is reported once at the higher severity.

### v1.9.1 (261007)

User manual and README rewritten for v1.9.0.

- Manual (`docs/manual.md`, `docs/manual.ko.md` v2.5.0): new section 6, Academic writing mode (where the targets come from, how cards and checks work, chat phrases, the three modes, learning a corpus and learning from edits, fact preservation); section 3 adds Claim Strength (a table of values, typical evidence and allowed wording) and `search audit`; section 8 adds `lint --academic` and `claim-strength` with real output; new section 11, Revision (comment format, `[CHANGE]` blocks, the letter-blind re-review phases, response-coverage and revision-claims); troubleshooting covers blocked plans, strict mode, the mode environment variable, learned styles, PubMed access and blind-review packets. Sections renumbered; the update section no longer lists writing commands.
- READMEs (4 languages): the academic-mode section is now a short summary and one table of chat phrases with what each does, linked to manual section 6.
- The phrases the docs promise now work: "suggest titles", "make this paragraph academic", and Japanese and Chinese drafting requests ("Introduction を書いて", "重写 Discussion") load the section card.
- `manuwright search audit` reports a PubMed network failure as such, not as a missing evidence.md.

### v1.9.0 (261007)

Academic writing mode: the writer gets the right examples and measured targets at every draft, and the prose that comes back is checked.

- Section style cards (`docs/academic_style/`): an always-on core card plus one card per section (title, abstract, introduction, methods, results, discussion, conclusion) with rhetorical moves, rules, a phrasebank, avoid/prefer pairs and model paragraphs in the register of high-impact clinical journals. `manuwright style card <section>` prints one.
- The SessionStart hook injects the core card; the UserPromptSubmit hook injects the section card when you ask to draft or rewrite a section ("서론 써줘", "draft the Discussion", "06_discussion.md 다시 써줘").
- `manuwright style learn [papers]` measures a corpus of good papers (your own, landmark, target journal; PDF, DOCX, MD, TXT; default: the PDFs in your library) per section: sentence length (mean, SD, 90th percentile), passive voice, we/our and hedges per 100 words, paragraph length, signature phrases shared across papers, sentence openers, transitions, and model paragraphs. Every card then includes them; the 90th percentile sets the long-sentence limit. The profile stays in `~/.manuwright/library/writing/profile/` and is never copied into a paper. PDF reading needs `pypdf` (now a dependency) or `pdftotext`.
- Prose checks (`scripts/academic_style.py`): AI-register phrases and words (delve, pivotal, "it is worth noting", "plays a crucial role", ...), trailing ", highlighting/underscoring ..." clauses, contractions, chat residue, bold in running text, lists in Introduction/Discussion, overlong sentences, sentences starting with a numeral, rhetorical questions, runs of Furthermore/Moreover, and "significant" without an estimate or *p* in Results and Abstract. Reported after each manuscript edit; `manuwright lint --academic` and `python scripts/academic_style.py check` run them on demand.
- `manuwright mode academic|strict|off` (or `config set writing-mode`, `MANUWRIGHT_WRITING_MODE`): academic is the default; strict blocks a write to a manuscript prose file whose new text has high-severity findings until it is rewritten; off turns the mode off. `manuwright check` shows the mode and the learned profile.
- The "make it academic" auto-trigger no longer fires on questions about the tool itself (programs, modes, features, hooks, updates).
- The paper agent rules and the manuwright skill tell agents to load the section card before drafting. Existing papers: `manuwright init --refresh-rules --all` (`manuwright update` offers it).
- Measured targets: `docs/academic_style/reference_profile.json` holds the style of 33 openly licensed original-research papers in JAMA Surgery, JAMA Network Open, Lancet, BMJ and Nature (2019-2022, before generative-AI drafting): sentence length (mean, SD, 90th and 95th percentile) and passive voice per section, verb, word and transition rates, and 3-4-word phrases shared by 4+ papers from 3+ journals, with source DOIs and licenses. Numbers only; no text from the papers is in the repository. Every section card shows these targets; the 95th percentile sets the long-sentence limit when no corpus was learned. NEJM, JAMA and Science papers were left out because their licenses do not allow text mining.
- The core card is rewritten from these measurements: plain verbs ("showed" about 5:1 over "demonstrated"; "used" 345 times against "utilized" once), voice by section (Methods 63% passive, Results 24%), "we" is normal, words that never occur in these journals, Bad/Good pairs and a pre-send check that no fact, number or citation was added or dropped. `writing_guide.md` (v0.6.0) replaces "Verb Upgrades" (used -> utilized, showed -> demonstrated) with a measured "Verb Choice" table and corrects the Results voice row.
- Always in context (ideas from caveman and ponytail): the SubagentStart hook gives subagents the core card; inside a paper folder every prompt gets a one-line reminder; "학술 모드 꺼줘", "academic mode strict" or "학술 모드 켜줘" switch the mode from the chat.
- `manuwright style preserve <old> <new>` fails when a style rewrite changed any `[EVID:id]`, number, *p* value or Table/Figure reference; `/style-pass` runs it on every section (style_transform_protocol v0.3.0).
- New prose checks: significance inflation ("marks a pivotal milestone"), vague attribution without a citation ("many believe"), synonym cycling, flat sentence rhythm in Introduction/Discussion; the trailing "-ing" rule is high severity only when it announces importance. Several patterns are adapted from unslop (MIT; `THIRD_PARTY_NOTICES.md`).
- Claim strength: an evidence.md entry may record `Claim Strength` (speculative, observed, supported, strong) and `Allowed Wording`. `manuwright claim-strength drafts` (and the post-edit lint) flags a cited sentence whose strongest verb (hedged, associative, directional, causal) exceeds what its evidence allows (idea from claude-scholar's claim schema). New imports carry the two fields.
- Letter-blind re-review for revisions: `manuwright blind-review packet` builds a packet of reviewer comments, original and revised sections and diffs without the response letter; `check` requires an expectation per comment, a blind verdict with an anchor, a final verdict, a basis for any verdict changed after reading the letter, and tagged new issues (regressions fail). It is now the prerequisite for recording response_alignment (idea from academic-research-skills; reimplemented).
- Learn from the author's edits: `manuwright style edits <ai> <edited>` (or `--git REV`) counts word substitutions and deletions between AI drafts and the author's version into `Style/pending_style_rules.md` (P0 = 2+ times); only rules the author ticks move into `Style/terminology.md` with `--apply`, where the lint enforces them.
- Evidence audit: `manuwright search audit` re-fetches every evidence.md entry with a PMID or DOI and scores the match (title 0.4, first author 0.3, year 0.2, journal 0.1; after claude-scholar), fails a DOI that PubMed maps to another record, and flags retractions, expressions of concern and errata.
- Review fixes (code review and a non-coder walkthrough): cards, reminders and subagent cards appear only inside a paper folder; the chat mode switch reacts only to a short imperative request (a question such as "학술 모드 꺼지면?" no longer turns it off); every AI-register phrase in a paragraph is reported, labelled *must fix* or *consider*; a learned style changes checks only from 3+ papers; academic checks and strict mode cover manuscript sections only (not references, letters or notes); fewer false positives (run-in bold headings, HR/OR/Table/P value as statistics, nouns and adjectives in claim grading); `style preserve` ignores italics; plan checks count ticked options and name missing sections in words; Korean section names for `style card`; help groups the writing tools with chat examples; plain error messages; READMEs open the mode with a five-step day-to-day guide.
- Second review: section cards also follow "정리", "후보", "추천", "보완" requests ("제목 후보 몇 개 줘"); a blocked draft names the exact problem (which placeholder on which line, approval not ticked, which items are empty, or the plan was edited after approval); the nine words the core card calls never-used (leverage, showcase, realm, underscore, intricate, paramount, seamless, holistic, meticulous) are must-fix, so strict mode blocks them, while statistical "high leverage" is exempt. Independent code review: a learn run that finds no usable paper no longer overwrites the style learned earlier; approving an edit rule matches it exactly (approving "used" no longer ticks "caused by"); the commented example in a new paper's evidence.md is no longer read as an entry; learned `Style/profile/` folders are gitignored and `init` writes a `.gitignore` for PDFs and learned profiles; claim grading reads negations and null results ("showed no difference" is a report), the noun "causes" and "have shown"; the chat mode switch reacts only when the sentence starts with the request and says when MANUWRIGHT_WRITING_MODE overrides it; a literature search request ("학술 검색") and a figure or table title no longer trigger style cards; missing files and duplicate Evidence IDs give one-line errors; "plays a key role" is a suggestion and "plays a crucial role" must-fix; "valuable insights", "promising avenue", "transformative" and "foster" are reported; "Fig.", "ref.", "mo." no longer split sentences; numbered affiliations are not numeral-start findings; `style edits --git` names an unknown revision.

### v1.8.30 (261006)

- New `manuwright check`: one screen showing whether the version is the latest, each agent's manuwright plugin (Claude Code and Codex: marketplace folder and version; opencode: skills), the main model (an agent name such as `claude` is flagged), the OpenRouter key when OpenRouter reviewers are set, auto-update, and registered papers whose agent rules are out of date, each ✗ with the command that fixes it.
- `manuwright init --refresh-rules --all` refreshes every registered paper; `manuwright update` asks once to do this after installing (interactive terminals only).
- `manuwright setup` recommends auto-update on the first run (Enter = on).
- Fix: `agents update` could not re-point Codex when the folder it was registered from still existed ("already added from a different source"); it now removes the old registration and adds it again.
- Tests no longer write the paper registry or settings to the real `~/.manuwright` (shared `MANUWRIGHT_HOME` fixture).

### v1.8.29 (261006)

- `manuwright update` refreshes the agent adapters itself after a successful install: it runs `manuwright agents update` with the newly installed CLI (`--no-agents` skips it), then lists the registered paper folders that need `manuwright init --refresh-rules`.
- Windows (uv install): the printed update line installs and refreshes in one paste: `uv tool install --force ...; if ($?) { manuwright agents update }` (works in PowerShell 5 and 7).

### v1.8.28 (261006)

- `manuwright guide` / `rules` find every cited guide: a guide name followed directly by Korean text (`writing_guide.md에`) was missed, because `\b` treats Hangul as a word character; path forms such as `./docs/x.md`, `engine/docs/x.md`, Windows paths and a sibling file in the same guide folder are now recognised, in the text and as arguments.
- `manuwright guide a b c` with one wrong name still prints the valid guides, then reports the unknown one (with suggestions) and exits non-zero.
- Scripts and hooks the CLI starts also write UTF-8 (`PYTHONIOENCODING`, unless already set), so their output does not fail through a cp949 pipe on Korean Windows.
- docs/workflow_reference.md lists `manuwright rules` and `manuwright guide`; tests check the rules footer line by line against the guides WORKFLOW.md cites, including the first one.

### v1.8.27 (261005)

- New `manuwright guide [name ...]`: the rules cite guides as `docs/<name>.md`, but a paper folder has no `docs/` (guides live in the installed engine). `manuwright guide` lists them, `manuwright guide writing_guide qc_guide` prints one or more in full (a `docs/…md` path also works; a typo gets suggestions), and each printed guide names the other guides it cites.
- `manuwright rules` (whole workflow or one section) now ends with the guides that text cites, as a ready `manuwright guide …` command, so none is missed; this includes guides named without the `docs/` prefix.
- The paper's agent rules (AGENTS.md, CLAUDE.md, GEMINI.md) and the manuwright skill say where the guides are and to read the ones for each step with `manuwright guide`. Existing papers: run `manuwright init --refresh-rules` inside each paper folder.
- The CLI writes UTF-8, so rules and guides (Korean text, ✅ 🔒) no longer fail when an agent reads them through a pipe on Korean Windows (cp949).

### v1.8.26 (261003)

- Releases are tagged automatically: after the tests pass on `main`, the new `release` workflow creates the `vX.Y.Z` tag and a GitHub Release (notes from this changelog) for the version in `harness/__init__.py`, unless that tag already exists. A merged version bump now reaches `manuwright update` without a manual tagging step.
- The style-pass hook no longer fires on pasted terminal logs: paths, URLs and identifiers (such as the repository name `Academic_writing_...`) are ignored when looking for an "academic style" request, so an install log ending in "Restart to apply changes" is not mistaken for one.

### v1.8.25 (261003)

- `manuwright setup`: the OpenRouter key can come from the clipboard. In Windows Terminal running PowerShell, pasted text never reached the hidden key prompt, even after v1.8.24. Copy the key and press Enter on the empty prompt: setup offers the key it finds on the clipboard (shown masked, only if it looks like an OpenRouter key, Y/n) before checking and saving it. On macOS the clipboard is read with pbpaste.

### v1.8.24 (261003)

- `manuwright setup`: the main model is a numbered list on Windows (and any terminal without the arrow-key menu) instead of a blank text prompt. Both the list and the arrow menu mark which agent CLI runs each model ("Claude Code installed", "Codex not installed") and put the models you can run first; a model id can still be typed. Typing an agent name such as `claude` is refused with a hint, because it is not a model id and would never flag a reviewer on the same model. The agent-reviewer prompt lists each agent with its install status.
- `manuwright setup`: pasting the OpenRouter key with Ctrl+V in a classic PowerShell window showed nothing, because the console sends Ctrl+V to the program as a control character, not the pasted text. The hidden key prompt now reads the Windows clipboard on Ctrl+V, and arrow/function keys no longer leak into the key.

### v1.8.23 (261003)

- Windows: `manuwright agents update` (and the Obsidian connect step, agent probes and `opencode models`) run agent CLIs by their full PATH location. npm-installed CLIs such as `muse` are `.cmd` shims that `shutil.which` finds but Windows' CreateProcess does not, so a bare name crashed with `FileNotFoundError: [WinError 2]`. A program that still cannot start is reported for that agent and the remaining agents continue.

### v1.8.22 (261003)

- `manuwright agents update` re-adds the Claude and Codex marketplaces from the current engine folder instead of refreshing the registered path. A reinstall that picked another Python (`python3.11` → `python3.12` site-packages) left them pointing at a deleted folder (`ENOENT` in Claude, `marketplace root does not contain a supported manifest` in Codex). Codex's `marketplace upgrade` only refreshes Git marketplaces, so it never updated the local one.
- Manual: how to check an update worked (`manuwright --version`, `update --check`, `claude|codex plugin marketplace list`).

### v1.8.21 (261002)

- Windows (uv install): `manuwright update` no longer runs `uv tool install --force` from inside the running `manuwright.exe`, which Windows cannot replace; the failed reinstall left a half-removed install (`ModuleNotFoundError: No module named 'manuwright'`). It now prints the command to run in a new terminal after closing agent sessions; the same command repairs a broken install.
- `manuwright update` with no newer release says "up to date" instead of reinstalling the current version (`--to` still reinstalls on request).

### v1.8.20 (261002)

- Windows (non-UTF-8 code page, e.g. cp949 on Korean Windows): `manuwright setup` no longer prints a `UnicodeDecodeError` traceback from a background thread while checking the Obsidian library connection. Output of agent CLIs (`claude`/`codex`/`agy mcp`, `opencode models`), `git ls-remote`, `uv pip freeze` and the `doctor` hook probe is now read as UTF-8 (undecodable bytes replaced) instead of the system code page.

### v1.8.19 (261001)

- `manuwright init --refresh-rules` (inside an existing paper) updates only its agent rule files (AGENTS.md, CLAUDE.md, GEMINI.md) to the installed engine, keeping `.bak` copies; `manuwright update` points to it. Template checkouts are left to `git pull`.

### v1.8.18 (261001)

- Supplementary material: a new `supplements` list in `project.json` (e.g. `drafts/supp_table_1.md`) is checked like tables and built as separate `supplementary_<name>` files. A `supp…` file listed under `tables` is refused, and two files with the same main table number are refused, because either would overwrite main Table N in the package.

### v1.8.17 (261001)

- `manuwright verify` (and status, packet, build) uses the project.json of the paper folder you are in; `--project` is only needed elsewhere.

### v1.8.16 (261001)

- Chat approval: when the author approves a plan in chat ("승인"), the agent records it with `manuwright approve <plan> --kind analysis|draft --approved-by NAME --quote "..."`; the box is ticked with who/when/what and a hashed receipt is written, so the plan-first hook lets the work continue. Agents still never approve on their own.
- Per-paper analysis environment: `manuwright env` builds a uv-managed Python 3.12 with `data/requirements.txt` (pandas, numpy, scipy, statsmodels, matplotlib, openpyxl) outside the paper folder and writes `data/environment.lock.txt`; `manuwright run <script>` runs analysis scripts with it. A broken system, Homebrew or pyenv Python no longer blocks analysis.
- OpenRouter key entry in `manuwright setup` shows one `*` per typed or pasted character (Backspace works) and then confirms the key as `sk-or-v1...abcd (N characters)` before checking it.

### v1.8.15 (261001)

- Personal library (`manuwright library`, `~/.manuwright/library/`): named Word styles and Word templates saved for a target journal, the team or yourself (the journal's style is suggested in `manuwright target`) (a .docx designed in Word becomes the base of the built manuscript via `docx.reference`), a team profile copied to each new paper, and a writing style (own/landmark/target-journal anchors, terminology, style spec) copied into each new paper's `Style/`. Style extraction and profile filling are agent tasks in the manuwright skill.
- Word style and reference format are per paper: new `manuwright target` (inside a paper folder) picks the target journal and that paper's Word style from menus and saves them in its `project.json`; `manuwright setup` no longer asks about Word style. `manuwright init` points to it.
- `manuwright setup` asks for the OpenRouter API key when OpenRouter reviewers are chosen (hidden input, checked with OpenRouter, saved owner-only in `~/.manuwright/secrets.json`, never in config.json); `critical_review.py` uses it when `OPENROUTER_API_KEY` is not set.
- Hardening after review: `--replace` stages a new Word template before touching the stored one; templates are checked to be real .docx files; a template's own line/page numbering is never duplicated; `docx.reference` must stay inside the paper and `build.json` stores it relative; Enter in `target` never switches the Word style by itself; the OpenRouter key is written owner-only via an atomic replace; `doctor` reports a saved key; `writing import` skips the engine's guide and example files.

### v1.8.14 (261001)

- `manuwright setup` says how each reviewer is paid: agent reviewers are labelled "Claude Code (subscription)", "Codex (subscription)", "Muse Code (subscription)", "Antigravity / Gemini (subscription)"; OpenRouter menus say "pay per use", opencode menus "opencode Go subscription". A one-line note explains what reviewers do and that the main model is the writer.

### v1.8.13 (261001)

- `manuwright setup` picks models from menus instead of typed ids: the main model from a list, and agent reviewers, OpenRouter and opencode models from arrow-key checklists (Space ticks, a number key fills a recommended set, Esc keeps the current choice). Numbered fallback without a POSIX terminal. The "not independent" check now matches `claude-opus-5-5` and `anthropic/claude-opus-5.5` as the same model.

### v1.8.12 (261001)

- Recommended reviewer models: `manuwright setup` offers numbered sets for OpenRouter (balanced, budget, strong) and opencode (Go, Go budget) with the newest GLM, Kimi, MiniMax, DeepSeek, Qwen, Xiaomi MiMo and Meituan LongCat models, checked against the live lists with an estimated cost per review; typed ids get a "did you mean" suggestion. `manuwright models` prints the sets. The default OpenRouter pool is now the balanced set. Free and contributor tiers are excluded (they may keep prompts).

### v1.8.11 (261001)

- Obsidian connect no longer freezes the terminal: the agent status checks (`codex`/`claude`/`agy mcp …`) run detached from the terminal, so an agent CLI can no longer leave it in raw mode where Enter does nothing; prompts restore the terminal first and treat Ctrl-C/Ctrl-D as "no".

### v1.8.10 (260930)

- Journal reference styles: `"journal"` in `project.json` (or `format-references --journal`) renders the bibliography and in-text markers for 14 presets — ICMJE/Vancouver, AMA (JAMA), NEJM, Lancet, Spine, The Spine Journal, BJJ, JBJS, Neurospine, J Neurosurg Spine, Global Spine J, CORR, Asian Spine J, Eur Spine J — with author cutoffs, page/issue/month/DOI forms, alphabetical order for CORR, grouped markers (`[1–3]`, superscript in Word). `--fetch` caches full PubMed metadata so journals that list every author get them.
- `manuwright setup` exits cleanly on Ctrl-C/Ctrl-D (nothing saved) and asks for OpenRouter models only when a bare `openrouter` reviewer is chosen.

### v1.8.9 (260930)

One batch release:

- `manuwright setup`: one interactive pass over the main model, reviewers and their models, the Word style, auto-update and the Obsidian library.
- DOCX style is configurable: save your default with `manuwright config set docx.<key> <value>` (font, size, heading/subheading size, line spacing, margins, line numbers continuous/page/off, page numbers center/right/off); a `"docx"` block in `project.json` overrides it for one paper (its target journal). The resolved style is recorded in `build.json`. Without either, the output is unchanged.
- `manuwright obsidian install`: installs the Obsidian plugin from its latest GitHub release into a chosen vault (asks first; enables it; optional MCP access; never overwrites). `agents install` offers it when the plugin is missing.
- Obsidian integration marked optional (recommended); without the plugin, `agents install` prints a one-line suggestion.
- CI fixes after v1.8.8: reviewer settings tolerate an environment without a home directory; a test compared a POSIX path string on Windows.

### v1.8.8 (260930)

One batch release (per the author's request, fixes are grouped instead of bumping per fix):

- **Any reviewer, any model.** `critical_review.py --reviewers agent[:model]` accepts `openrouter:<id>`, `claude`, `codex`, `opencode`, `muse` and `agy`, each with an optional model. Local CLIs run in an empty temporary folder in read-only/plan modes and are asked for a text-only answer (Antigravity otherwise tried a shell tool, was auto-denied in headless mode and returned nothing). Tested on the demo manuscript: Codex, opencode (kimi-k3), Muse, Antigravity and four OpenRouter models all returned full reviews.
- **Settings.** `manuwright config set main-model|review.reviewers|review.openrouter-models|review.<agent>-model ...` (and `unset`). Reviews default to these settings; a reviewer that uses the main writing model is flagged `not_independent`.
- **Obsidian integration.** `manuwright obsidian status|connect` registers the "Academic Paper Citation Manager" MCP server (`rag-obsidian`) for Claude Code, Codex, opencode, Antigravity and Muse (asks first, skips connected agents, backs up edited JSON). `manuwright agents install` offers it when the plugin is found. `manuwright evidence import-obsidian <citekey>` turns a vault note (CSL fields and AI summary) into an `abstract-only` evidence entry. Verified on this machine: Codex, Muse and opencode called the library over MCP; Claude Code was already connected; Antigravity needs its first MCP call interactively.
- Manual: submission stage (bindings, checklist, review rounds, stale reviews, build), Obsidian and reviewer sections.
- 414 tests pass.

### v1.8.7 (260930)

- **Reference strings from PubMed imports**: `search_pubmed.py` wrote "et al.." and no period between title and journal ("...: A meta-analysis J Back Musculoskelet Rehabil"), which then appeared in every built reference list. Fixed, with a test; the old test had encoded the double period. Found while visually checking the first fully built DOCX package of the synthetic demo paper.

### v1.8.6 (260930)

Second end-to-end run: four agents drafted sections (Codex Methods, Antigravity Results, Muse Introduction, opencode Discussion), Claude wrote Title/Abstract/Conclusion, the draft profile reached PASS, and Codex acted as the independent semantic reviewer (round 1: 13 findings; round 2: 12 resolved, 1 escalated per Rule 9). Engine fixes found on the way:

- The edit-time lint hook ignored the paper's own terminology registry and kept flagging a term the approved plan chose ("MIS"). It now reads `terminology` from the nearest `project.json`, like `verify`.
- A freshly initialised manifest names `ai_usage.json`/`checklist.json`; before those submission records existed, `verify --profile draft` and `packet` stopped with "No such file". They are now skipped until they exist; the submission profile still blocks on them.
- `manuwright search "<query>"` works as documented (the `search` subcommand is implied).
- New user manual with screenshots: `docs/manual.md`, `docs/manual.ko.md`.
- 406 tests pass.

### v1.8.5 (260930)

Found in an end-to-end run on synthetic trial data (init, analysis plan, approval, analysis, tables, checks):

- **Template hooks silently turned off after a `cd`**: `.claude/settings.json` called `sh scripts/hooks/run.sh ...` with relative paths. Once the agent changed directory in its shell, every hook failed with exit 127, which Claude Code treats as a non-blocking error, so plan-first writes were allowed. Hook commands are now anchored to `$CLAUDE_PROJECT_DIR`. Regression test runs the gate from an unrelated folder.
- `verify` names the missing artifacts instead of "one or more declared artifacts are missing".
- Confirmed in the same run: analysis scripts blocked before the plan was approved, allowed after `record-approval`; a Results section blocked without an approved draft plan; 50 table numbers matched the results CSVs; a wrong mean (61.2) was caught with the closest true value (60.4).
- 403 tests pass.

### v1.8.4 (260930)

- **New README** in the style of popular agent-tool repositories: logo, one-line pitch, badges, before/after, how it works, install per agent, commands, workflow, FAQ (en/ko/ja/zh). Everything the old README held moved verbatim to `docs/guide/overview*.md`; changelogs moved to `CHANGELOG*.md`.
- **Logo**: a fountain-pen nib cut by a checkmark (craft + verification), made with Antigravity. `assets/logo.png` (main), `assets/logo-alt.png` (check flowing from the nib), each with a transparent dark-mode version and the original source.
- WORKFLOW Rule 12 now points version and changelog updates at the plugin manifests, README install tag and `CHANGELOG*.md`.

### v1.8.3 (260930)

- Test isolation: the installed-engine tests registered their temporary projects in the real `~/.manuwright/projects.json`. They now use a throwaway `MANUWRIGHT_HOME`. No engine change.

### v1.8.2 (260930)

- **Renamed `paperflow` to `manuwright`** ("manuscript" + "-wright", a maker, as in playwright). `paperflow` is already taken on PyPI and GitHub. Command `manuwright`, package `manuwright/`, plugin `manuwright@manuwright`, skills `manuwright` and `manuwright-verify`, settings folder `~/.manuwright`, environment variables `MANUWRIGHT_*`. Entries below keep the old name as released.
- Upgrading from v1.8.0/1.8.1: remove the old install first (`paperflow` plugins/skills in each agent, `uv tool uninstall paperflow`), then install `manuwright` and run `manuwright agents install`. Move `~/.paperflow` to `~/.manuwright` to keep the project registry and settings.

### v1.8.1 (260930)

- **Codex enforcement fix**: Codex writes files with `apply_patch` and reports the patch in `tool_input.command` (no `file_path`), so the plan-first gate never fired there. The gate and lint hooks now read every file path in the patch; hooks match `apply_patch` explicitly. Found in a live Codex session after installing v1.8.0.
- `doctor` warns about missing pytest only in a source checkout. `paperflow agents` output no longer interleaves with child output.
- 401 tests pass (+3 Codex patch tests).

### v1.8.0 (260930)

Milestone: **two-track distribution**. The same engine now runs as the clone-and-run template (Track A, unchanged) or as an installed `paperflow` CLI with adapters for Claude Code, Codex, Antigravity, opencode and Muse (Track B). Summary of v1.7.6 to v1.7.10 plus:

- README "Installation: two tracks" section; `docs/migration_guide.md` (opt-in, non-destructive migration of a copied folder; Track A update set).
- `docs/distribution_plan.md` marked implemented.
- Release tags `vX.Y.Z` are the update channel for `paperflow update`.

### v1.7.10 (260930)

- **Phase 4, agent adapters**: one install now carries a Claude Code and Codex plugin (skills `paperflow` and `paperflow-verify`, hooks for the session contract, plan-first gate, lint and style intent), a root `plugin.json` for Antigravity (`agy`), and skills for Muse and opencode. `paperflow agents install|update [--only ...] [--dry-run]` runs each agent's native command, using the installed engine folder as the plugin root so adapters always match the CLI. Plugin hooks call `paperflow hook <name>`, stay silent inside a template checkout that already runs its own hooks, warn on plugin/CLI version skew, and refresh adapters in the background when auto-update is on.
- `paperflow init` writes the shared `docs/agent_bootstrap.md` rules into `CLAUDE.md`/`AGENTS.md`/`GEMINI.md`.
- 398 tests pass (+8 adapter tests). Validated with `claude plugin validate`, `agy plugin validate` and `muse skills validate`.

### v1.7.9 (260930)

- **Phase 3, setup and updates**: `paperflow init` (starter paper folder from the engine templates; never overwrites, never approves), `paperflow rules [keyword]`, `paperflow update [--check|--to]` (reinstalls a tagged release, logged, one-command rollback) and opt-in `paperflow config set auto-update on`. Auto-update applies patch releases only, at most once a day, and waits when a registered project pins the engine or holds a fresh semantic review/human signoff.
- Manifest `engine` pin (e.g. `">=1.8,<1.9"`); `verify` reports `engine_pin` BLOCKED on mismatch.
- 390 tests pass (+10 lifecycle).

### v1.7.8 (260930)

- Windows CI fix: two v1.7.5 tests compared snapshot keys with `/`; snapshot keys use the OS separator. Tests now build the expected key with `Path`. No engine change.

### v1.7.7 (260930)

- **Installed CLI, phase 2 (preview)**: `pyproject.toml` packages the engine as `paperflow` (`uv tool install git+...@tag`). `paperflow doctor|status|verify|packet|build|record-approval` wraps `python -m harness`; `paperflow citations|numbers|gate|lint|verify-all|search|...` wraps each script with the same flags and fills project paths from the current folder when omitted. The wheel is an allowlist (code, terminology, WORKFLOW, docs, gate template); no PDFs, profiles, drafts or data.
- `check_gate.py` / `verify_all.py`: new `--base-dir` for the project root (default unchanged).
- CI builds and installs the wheel, then runs installed-engine tests outside the package. 380 tests pass (+3 installed-only).

### v1.7.6 (260930)

- **Distribution plan** (`docs/distribution_plan.md`): two tracks from one repository. Track A keeps the clone-and-run template. Track B (planned v1.8.0) adds an installed `paperflow` CLI plus thin adapters for Claude Code, Codex, Antigravity (`agy`), opencode and Muse. Updates are checked automatically and applied explicitly, with opt-in auto-update that never stales a paper's fresh reviews. Reviewed with Codex (gpt-6-astra) and compared with Spec Kit, OpenSpec, caveman and ponytail.
- **Phase 1, compatibility contract** (`tests/test_compat_contract.py`, 22 tests): every script runs from a raw checkout and an unrelated cwd (space and Unicode path) without `PYTHONPATH`; legacy citation/number defaults stay engine-relative; the gate hook resolves the edited file from the event cwd; two manifests in one process stay independent.
- 379 tests pass.

### v1.7.5 (260929)

Improvements from a Claude + Codex (gpt-6-astra) co-review.

- **Submission records are validated field by field**: every checklist item needs a unique id, and PASS needs a manuscript location, NOT_APPLICABLE a reason; other statuses fail. Previously `{"status":"PASS"}` alone passed. When AI was used, each `tools` entry needs `tool` and `role`.
- **Abstract identity**: the manifest's `abstract` must be one of the published `artifacts`, and a published abstract file must be declared, so the check cannot test a different file or silently skip.
- **Project terminology and Style Spec**: optional `terminology` and `style_spec` manifest keys. Lint uses the project registry, `style_metrics` runs `check_style.py`, and both files enter the review snapshot.
- **Actionable failures**: harness `detail` now lists the first issues (artifact, line, value) instead of `False`. Packets include checklist/AI records and list `omitted_sources` known only by hash.
- **Preflight**: `doctor` reports `python_supported`, exercises the Claude gate hook (`hooks.ok`), and prints `warnings`. Hook errors print a WARNING instead of passing silently; `run.sh` warns when no Python exists. New `requirements-dev.txt` (used by CI).
- **Leaner context**: project tree, file-role table, command catalog and PubMed options moved from `WORKFLOW.md` (56 KB to 30 KB, loaded every session) to `docs/workflow_reference.md`. Command examples use portable `python scripts/...` paths. `/verify` example adds the `--cross-check` flags.
- 357 tests pass. `docs/harness_guide.md` v1.0.5.

### v1.7.4 (260908)

- **`profile/` templates are now shipped**: `profile/example_authors.md` (placeholder skeleton for corresponding author, co-authors, funding boilerplate, IRB/trial registry) and `profile/example_journals.md` (13 worked journal entries — in-text style, author cutoff, page range, ORCID policy, submission checklist). Copy them to `profile/authors.md` / `profile/journals.md`, which stay gitignored.
- `.gitignore`: `profile/` → `profile/*` plus negations. Git cannot re-include a file whose parent directory is excluded, so the templates were unreachable under the old pattern; real profile files remain ignored (verified).
- **Test portability fix**: `test_cli_verify_hash_resolves_relative_paths_from_project_root` hashed `drafts/05_results.md`, a fixture that only exists in this template repo — it failed in every downstream project, which lays `drafts/` out per paper. It now hashes a file the harness itself ships.

### v1.7.3 (260908)

- Verified v1.7.2 on Korean Windows: 344 tests, 9/9 CI, and 37 synthetic error-injection scenarios through the real CLI — the 25 draft/revision scenarios from v1.7.1 plus 12 new ones for `numeric_scope` (number in a non-result section without `numeric_artifacts`/exemption, empty reason, exempting a results file, exempting an already-bound file) and `revision_scope` (stale original section listed while REVn exists, CHANGE target missing from artifacts, REV2 letter with REV1 artifacts). All blocked/passed as designed.
- `docs/project.example.json`: add the `numeric_exemptions` key so the new v1.7.2 field is discoverable from the template manifest.
- README ko/ja/zh: localize the v1.7.2 changelog entry (was English-only). Headers → v1.7.3; `harness/__init__.py` (doctor) → 1.7.3; `docs/harness_guide.md` → v1.0.3.

### v1.7.2 (260907)

- Bind revision claims and latest section versions to the actual submission files.
- Reject unchecked numerical artifacts; require explicit reasons for non-result exclusions.
- Detect p-value table columns even when headers contain numbers; preserve header number checks.
- Synchronize doctor version and add regression tests for submission scope.

### v1.7.1 (260908)

**Post-merge verification of v1.7.0 (PR #1) — 4 defects fixed, doc sync**

- **CI never ran on v1.7.0.** `.github/workflows/tests.yml` had the OS-matrix line nested under setup-python `with:`, so every run died at workflow-parse time (0 s). The 3-OS × 3-Python matrix now executes (9/9 green on main).
- **Windows cp949:** the new `test_harness.py` / `test_review_regressions.py` read files without `encoding='utf-8'` → 3 failures on Korean Windows, hidden by the dead CI. Fixed; 333 tests pass.
- **Build filenames:** `harness build` stamped the UTC date (yesterday's `_YYMMDD` between 00:00–09:00 KST) and omitted `_REVn` for revision packages (Rule 5). Now `manuscript_YYMMDD.docx` for initial submissions and `manuscript_REV1_YYMMDD.docx` / `response_letter_REV1_…` / `table_N_REV1_…` for revisions. Synthetic REV1 build test added; `docs/harness_guide.md` v1.0.1.
- **`CLAUDE.md` now imports `WORKFLOW.md`** (`@WORKFLOW.md`), so Claude Code auto-loads the shared rules instead of relying on a "read it first" instruction. Stale "CLAUDE.md is the core-rules file" references in `WORKFLOW.md`/README updated to `WORKFLOW.md`.
- Verified end-to-end on synthetic projects through the real CLI: 12 draft-profile and 13 revision-profile error-injection scenarios (unregistered citation, `todo` evidence, number not in CSV, plan edited after approval, ghost revision, unanswered/placeholder response, REV2-vs-REV1 baseline) were all blocked as designed; DOCX structure matches `docs/docx_guide.md`.

### v1.7.0 (260906)

- Fixed F01–F09: citation status/duplicate IDs, p-value bounds, placeholders, gate identity, plan completeness, revision baseline and reviewer fallback.
- Added shared WORKFLOW.md, standard AGENTS.md and GEMINI.md bootstraps.
- Added manifest-based verification profiles, context-bound results, content-bound approvals, review packets/state, and gated DOCX packaging.
- See [shared engine guide](docs/harness_guide.md) for setup, migration and remaining limits.

### v1.6.4 (2026-08-30)

**Full harness review (Claude Fable) — 16 defects fixed, 33 regression tests**

- **Gate false-PASS / false-FAIL / crash (HIGH):** `check_citations.py` now FAILs malformed or non-ASCII `[EVID:…]` tags (`o'brien_2021`, `müller_2020`) instead of silently reporting PASS with 0 tokens; `search_pubmed.py` slugifies generated ids and uses the full last name. `check_numbers.py`: a ragged results-CSV row no longer crashes the gate; manuscript `p<0.001` matches a CSV cell `<0.001` (same or looser bound); uppercase `P<0.05` is a p-comparison; spine-level / code-style suffixes (`L4-5`, `C5-6`, `COVID-19`, `ICD-10`) are structural, not results; ROUND_HALF_UP accepted alongside banker's rounding (2.675 → 2.68).
- **Enforcement actually on across platforms:** hooks run via new `scripts/hooks/run.sh` (`py` if present, else `python3`) — previously every hook exited 127 on macOS/Linux and Rule 7/8 was silently off. `enforce_gates.py` now also rejects a plan with *no* approval checkbox (Rule 9 wording was not enforced).
- **`check_gate.py`:** artifact paths compared slash-insensitively (`drafts\05_results.md` == `drafts/05_results.md`, incl. `--verify-hash` / `--cross-check`); multi-block gate files are split per `artifact:` and `--artifact` selects the block — an earlier block's FAIL can no longer be masked by a later PASS; multiple blocks without `--artifact` fail loudly. `_TEMPLATE.GATE.md` documents this.
- **`check_response_coverage.py`:** citation-shaped brackets (`[12]`, `[3-5]`, `[EVID:id]`) are no longer treated as placeholders — rebuttals citing literature pass.
- **Minor:** `check_abstract.py` half-up rounding; `format_references.py` accepts `author_year_keyword` ids in author-year mode (docs aligned: `evidence_guide.md` v0.3.1); `compile_response_docx.py` no longer rewrites "# Response to Reviewers" as "Response: to Reviewers"; line numbers after code fences correct in `check_citations` / `check_numbers` / `check_coverage`; `check_coverage.py` counts markdown-table rows separately; `check_abbreviations.py` allowlist matches `COVID-19` via stem; `lint_manuscript.py` catches italic `*p* = .02` and stops flagging "group = 30".
- Tests 262 → 295.

### v1.6.3 (2026-07-02)

**Mechanical submission-error checkers (advisory-first)**

- **`scripts/check_crossrefs.py`** — verifies in-text "Table N"/"Figure N" mentions against the actual `table_*.md` files and figure-legend entries: broken references (the desk-reject trigger nothing else caught), unreferenced tables/figures, and out-of-order first mentions. Handles "Tables 1 and 2", "Figure 2-4", "Fig. 1A"; ignores code fences/HTML comments; skips a kind loudly instead of flagging everything when its inventory is missing. Advisory by default; `--fail-on-broken` / `--fail-on-unreferenced` / `--fail-on-order` to gate.
- **`scripts/check_abbreviations.py`** — define-at-first-use audit with abstract and body as independent scopes (journals require both). Emits `ABBREV_UNDEFINED` / `ABBREV_DEFINED_AFTER_USE` / `ABBREV_REDEFINED` / always-advisory `ABBREV_SINGLE_USE`. Deliberately advisory — detection is capitals-only (2-6 letters, `-digits`, plural `s`) with a built-in statistical allowlist (CI, SD, OR, HR, ...) extendable via `--allow`; `--strict` gates definition issues only.
- **`scripts/check_response_coverage.py`** — the opposite face of the ghost-revision gate: did the response letter answer **every** reviewer comment? Parses the `Reviewer #N:` / `Comment N)` / `Response:` structure, blocks missing/empty/`[placeholder]` responses, and with `--comments` cross-checks the original reviewer_comments file (`COMMENT_UNANSWERED` fails; unparseable original warns, `--strict` fails). Fails by default — a skipped comment is binary.
- Design principle per author feedback: mechanization only for binary facts; judgment stays human+LLM. Docs updated (`CLAUDE.md`, `docs/qc_guide.md` §3.7/§4.2, `docs/revision_guide.md`). 40 tests (262 total).

### v1.6.2 (2026-07-02)

**Abstract Keywords enforced**

- The `**Keywords:**` line at the bottom of `drafts/02_abstract.md` was easy to miss (no lint, no explicit rule). Three-layer enforcement: (1) the template now names the requirement and gives an example, (2) `docs/writing_guide.md` § 02. Abstract lists a Keywords rule (3-6 MeSH-preferred terms, semicolon-separated), and (3) `scripts/lint_manuscript.py` detects abstract files and emits `KEYWORDS_MISSING` / `KEYWORDS_EMPTY` / `KEYWORDS_TOO_FEW` / `KEYWORDS_TOO_MANY` — the PostToolUse `lint_on_edit` hook already surfaces lint on edits, so an empty Keywords line is now caught the moment the abstract is touched. Semicolon and comma separators both counted. 7 tests (222 total).

### v1.6.1 (2026-06-30)

**`/editor-review` uses the same reviewer picker as `/critical-review`**

- The editorial desk-screen now offers the identical model-selection UX as `/critical-review`: an `AskUserQuestion` reviewer picker over the same pool — the four OpenRouter models (`scripts/critical_models.txt`) + local Claude + Codex — only the role differs (`--role editor`, prompt `editor.txt`). Selecting just `Claude` gives the single Opus subagent (no key). Codex is orchestrated via `codex:codex-rescue` (it is not a `critical_review.py` model — that script handles OpenRouter + local Claude). Command + protocol §5 updated; also fixes the ja/zh README headers that were left at v1.5.10 while their changelog already listed v1.6.0.

### v1.6.0 (2026-06-29)

**Editorial desk-screen — high-impact-journal editor assessment (`/editor-review`)**

- A new evaluation that goes beyond mechanical QC and reviewer-level critique: an **Editor-in-Chief / Clinical Editor desk-screen at the high-impact tier**. It identifies the manuscript's own field, benchmarks the paper against what that field's high-impact journals actually publish, and judges **clinical validity** (practice-changing? MCID/effect, not just p?), **scope/novelty fit**, and **methodological/analytic adequacy** — then returns a `SEND FOR PEER REVIEW` / `BORDERLINE` / `DESK REJECT` verdict with the concrete **additional validation needed to compete**, or a realistic lower-tier journal if the bar is out of reach.
- Canonical prompt `scripts/critical_prompts/editor.txt` (single source). Runs as a single Opus subagent (no API key) **or** a multi-model panel via `scripts/critical_review.py --role editor`; optional medical-kag / PubMed benchmark of the real high-impact literature. Exposed as `/editor-review`; documented in `docs/critical_review_protocol.md` §5. Advisory (judgment-based) — does not replace the grounded gates. Tests added.

### v1.5.10 (2026-06-28)

**Test-coverage hardening, round 2 (MEDIUM gaps)**

- Added tests for the remaining coverage gaps from the full review: `search_pubmed.py` pure formatters (`format_citation` author-count branches, `guess_study_design` ladder); `check_abstract.py` (abstract more precise than body → fail, integer match, multi-file body aggregation, comparator preserved in the issue); `check_numbers.py` (p-value `>` comparator pass/fail, `is_structural_number` for heading/`Table N`/`Figure N`/bare-year); `check_style.py` (`mean_sentence_length`/`paragraph_count` tolerance, `split_sentences` abbreviation/decimal protection); `check_citations.py` (`require_citations`, `fail_abstract_only` toggles); `format_references.py` (`smith_2020a` disambiguation, `--convert` write path); `check_coverage.py` (`--fail-on-unrealized`). 214 tests total (was 170).

### v1.5.9 (2026-06-28)

**Test-coverage hardening on enforcement paths**

- A full-review coverage analysis found that several *enforcement contracts* had no test, so a regression could silently disable them. Added tests for: `verify_all.py` top-level `OVERALL: PASS` verdict and its `--cross-check` (+ `--evidence`/`--results`) pass-through to `check_gate.py`; `check_coverage.py` exit codes for `--fail-on-over-citation` / `--fail-on-unknown` / `--fail-on-uncited-verified` (advisory-by-default vs blocking); and `check_revision_claims.py` `--strict` escalation (a missing original section is a warning by default, a failure under `--strict`). 170 tests total (was 163).

### v1.5.8 (2026-06-28)

**Unify the `[EVID:id]` regex (full-review consistency fix)**

- `extract_claims.py` defined its own permissive `[EVID:([^\]]+)]` pattern while `check_citations.py` (and the scripts that reuse it — `check_coverage.py`, `format_references.py`) use the restrictive `[A-Za-z0-9_.-]+`. Valid slugified ids match both identically, but the drift meant a malformed tag could be extracted yet not validated/converted. `extract_claims.py` now imports the canonical `EVID_RE` from `check_citations.py`, so all four scripts share one source of truth. No behavior change for valid ids; 163 tests green.

### v1.5.7 (2026-06-28)

**Bug fixes from a full code audit**

- **Gate cross-check now fails on any live FAIL** (`check_gate.py`) — previously, if a cross-checked dimension failed the live re-run *and* the ledger also recorded FAIL, the gate treated that as "consistent" and did not add a failure, so a broken artifact could still pass when the dimension was not also a `--require-check`. A live deterministic failure now always fails the gate, regardless of the ledger.
- **Plan-first hook no longer fails open on a relative cwd** (`hooks/enforce_gates.py`, `hooks/lint_on_edit.py`) — a relative/missing `cwd` normalized the path to e.g. `drafts/05_results.md` (no leading slash), so the `"/drafts/"` / `"/data/.../py/"` checks did not match and the Rule 7/8 gate was skipped. Paths are now normalized to a leading slash before the check. (Latent: production always sends an absolute cwd.)
- +2 regression tests (163 total).

### v1.5.6 (2026-06-28)

**Abstract↔body number consistency + medical-kag synthesis workflow**

- **`scripts/check_abstract.py`** — checks that every number stated in the abstract also appears somewhere in the body sections (rounding-tolerant), catching the classic reviewer complaint of an abstract-only figure. Complements `check_numbers.py` (which ties numbers to `results/*.csv`); p-value tokens are excluded by default (`--include-p-values` to include). Automates the Abstract↔Methods↔Results↔Tables consistency that Rule 3 / QC Round 1 require. 5 tests.
- **medical-kag synthesis → Discussion/Limitations workflow** (`docs/medical_kag_protocol.md`) — `compare_interventions` / `conflict synthesize` output is rich but noisy (bibliometric outcomes, empty values, KG-normalized names); documents how to filter to clinical outcomes, ground every number/citation, and gate the result, with a Discussion/Limitations skeleton.

### v1.5.5 (2026-06-28)

**CI: run the test suite on every push/PR**

- **`.github/workflows/tests.yml`** — GitHub Actions runs the full pytest suite on pushes to `main` and on pull requests, across Python 3.10 / 3.11 / 3.12, so a change that breaks any verification script is caught before it lands. A status badge is shown at the top of the README.

### v1.5.4 (2026-06-28)

**MCP-independent reference formatter (Phase 7)**

- **`scripts/format_references.py`** — converts drafting-time `[EVID:id]` tags into a submission-ready reference list and in-text citations, reading only `knowledge/evidence.md` (no medical-kag required). Two styles: **numbered** (Vancouver — `[EVID:id]` → `[N]` by first appearance, list numbered in that order) and **author-year** (`(Author, Year)`, alphabetical list). `--convert` writes each section with tags replaced to a sibling `*_formatted.md` (never in place); a cited id absent from evidence.md is left unconverted and reported (and makes the run non-zero). Complements the medical-kag `reference` tool, which stays available when connected. 7 tests (156 total).

### v1.5.3 (2026-06-28)

**Coverage audit refocused on over-citation (not orphan-as-waste)**

- **Over-citation detection** — `check_coverage.py` now flags sentences carrying more than `--max-citations-per-sentence` (default 4) `[EVID:id]` citations (citation stuffing / padding). This and **unknown citations** are the real quality signals; `--fail-on-over-citation` / `--fail-on-unknown` are the meaningful blocking flags.
- **Reframed orphan/uncited as neutral** — an uncited-but-registered reference is normal curation (you cite only what is necessary), **not** wasted work. The prior "verified work unused" framing is removed; uncited refs and unrealized draft_plan items are reported as neutral information. `--fail-on-uncited-verified` / `--fail-on-unrealized` remain only for strict full-use policies and are off by default. Coverage tests now total 8 (149 suite-wide).

### v1.5.2 (2026-06-27)

**Citation coverage / orphan audit**

- **`scripts/check_coverage.py`** — a Phase 6 QC audit against `knowledge/evidence.md`: reports **orphan references** (registered but never cited; verified-but-uncited flagged as wasted work), **citation density** per manuscript section, **unknown citations** (cited but unregistered), and — with `--draft-plan` — **unrealized claims** (planned in the Claim→Citation map but never cited in the body). Advisory by default; `--fail-on-orphan-verified` / `--fail-on-unrealized` / `--fail-on-unknown` make any dimension blocking. Reuses `check_citations.py` parsing so the two stay in lockstep. 7 tests (148 total).

### v1.5.1 (2026-06-26)

**Translated-README documentation-table parity**

- Added the missing File Roles rows to the Korean/Japanese/Chinese READMEs so they match `README.md`: `docs/debate_protocol.md` and `docs/critical_review_protocol.md` (all three), plus `scripts/critical_review.py` (ja/zh). Docs-only; no code change.

### v1.5.0 (2026-06-26)

**Gate cross-check (ledger ↔ live) + doc/version auto-sync policy**

- **Gate cross-check** (`scripts/check_gate.py --cross-check LABEL=PATH`) — re-runs the canonical checker live for the deterministic dimensions (`citation` / `numbers` / `revision_claims`) and fails the gate when the ledger's recorded status disagrees in either direction, catching a stale or fabricated `PASS`; loud-fails when a source is unreachable. Forwarded by `scripts/verify_all.py` and wired into the canonical gate commands (`review/gates/_TEMPLATE.GATE.md`, `docs/verification_protocol.md` v0.3.0, CLAUDE.md). +6 regression tests (141 total).
- **Doc/version sync + auto commit-push policy** (CLAUDE.md Rule 12) — every harness code/bug change now bumps the version, updates the affected docs, and auto-commits/pushes (with explicit STOP conditions for sensitive or destructive cases).

### v1.4.1 (2026-06-24)

**Template-gate hardening + `/verify` freshness forwarding**

- **Template-aware plan gates** — `scripts/hooks/enforce_gates.py` now treats unresolved `analysis_plan.md` / `draft_plan.md` templates or unchecked approval boxes as not approved, applies to `Write|Edit|MultiEdit`, and avoids false positives for legitimate citation-style `[N]` text.
- **Fresh `/verify` gate checks** — `scripts/verify_all.py` now forwards `--verify-hash` to `check_gate.py`; README/CLAUDE/slash-command examples include freshness inputs.
- **Windows/template hygiene** — PubMed command examples use `python scripts/search_pubmed.py`, generated root-level DOCX artifacts are ignored, and regression tests cover the new hook and freshness-forwarding behavior.

### v1.4.0 (2026-06-24)

**Citation stance + evidence comparison table (GraphRAG-backed)**

- **Citation stance** (`/cite-stance [claim|section]`) — classify how each cited source relates to a claim (supporting / contrasting / mentioning) so the Discussion stays balanced; flags "one-sided" when contrasting evidence exists but is not cited (overclaim-by-omission guard). New Citation-Stance verifier (`docs/verifier_prompt_templates.md`); medical-kag `conflict` surfaces missing contrasts, evidence.md fallback. Scite-style, claim-specific.
- **Evidence comparison table** (`/evidence-table [topic|ids]`) — assemble a "summary of included studies" table (study / design / n / intervention / outcome / result / LoE) for the Discussion or a PRISMA supplement. `scripts/evidence_table.py` is the deterministic formatter; medical-kag structured data primary, evidence.md fallback. Elicit-style. Tests added.

### v1.3.0 (2026-06-24)

**Citation assist — suggestion + per-claim verification (GraphRAG-backed)**

- **Citation suggestion** (`/suggest-citation [claim]`) — given a draft claim, retrieve the best `[EVID:id]` candidates via the medical-kag knowledge graph (GraphRAG), falling back to `knowledge/evidence.md` + `scripts/search_pubmed.py` when the MCP is unavailable. The author picks; new sources are registered in evidence.md (PMID/DOI verified) before they become citable, so grounding holds.
- **Per-claim verification report** (`/verify-claims [section]`) — `scripts/extract_claims.py` pulls every `[EVID:id]`-tagged sentence, then the Semantic-Citation Verifier classifies each as SUPPORTED / PARTIAL / UNSUPPORTED into `review/claim_verification.md` (a Phase-6 QC "claim map", deeper than `check_citations.py`'s existence check). New `docs/citation_assist_protocol.md`; both operations degrade gracefully to evidence.md. Tests added.

### v1.2.0 (2026-06-22)

**medical-kag MCP integration — knowledge graph alongside evidence.md**

- **Grounding-preserving KAG integration** — the `medical-kag-remote` MCP (a spine-surgery knowledge-augmented graph) plugs in as an upstream discovery/analysis/format engine, while `knowledge/evidence.md` stays the single canonical citation ledger: anything the graph surfaces is registered as `[EVID:id]` (PMID/DOI verified) before it can be cited, so `check_citations.py` still gates everything. New `docs/medical_kag_protocol.md` maps the tools to phases — discovery + structured extraction (Phase 1), evidence-chain / intervention-comparison / GRADE synthesis for claims + Discussion (Phase 3-4), conflict / overclaim guard (Phase 6), journal-style reference lists (Phase 7).
- **Additive + fallback** — the MCP is never a dependency: if it is unavailable (e.g. an unauthenticated remote session), the workflow degrades to `scripts/search_pubmed.py` + manual evidence.md. Wired into CLAUDE.md (Rule 1, STOP signals, Phase 1, Quick Commands) + AGENTS.md for Codex parity.

### v1.1.2 (2026-06-21)

**Fix — hooks read UTF-8 stdin (Korean intent on Windows)**

- The `UserPromptSubmit` / `PreToolUse` / `PostToolUse` hooks now reconfigure stdin to UTF-8. On Windows (cp949 default) the JSON payload Claude Code emits was mis-decoded, so non-ASCII prompts — e.g. the Korean auto-trigger "학술적으로 바꿔줘" — silently failed to match. Added an end-to-end UTF-8 stdin test.

### v1.1.1 (2026-06-21)

**Style enforcement — measurable gate + Codex parity**

- **Deterministic style metrics** — `scripts/check_style.py` (`extract` / `check --spec`) measures word count, mean sentence length, paragraphs, citation density, and hedging, and flags deviations from the Style Spec targets — the "check_numbers for style". Wired into `lint_on_edit.py` (surfaces `[STYLE-METRIC]` deviations on each draft edit when a Style Spec exists) and the Phase 5/6 gates. Tests added.
- **Codex parity + calibration** — `AGENTS.md` now tells non-Claude runtimes to run the style-pass (`check_style.py` + Style-Conformance verifier) explicitly, since the hooks are Claude Code-only. The Style Spec template gains a before→after calibration example (few-shot steers the transform better than abstract rules).

### v1.1.0 (2026-06-21)

**Style transformation — rough draft → bound journal style, reliably**

- **Style Spec + Style-Conformance Verifier** — bind ONE exemplar (`Style/own/` or `Style/target_journal/`) into a compact, always-loaded `drafts/style_spec.md` (`docs/style_spec_template.md`), then transform section-by-section and verify each section against the spec with an independent **Style-Conformance Verifier** (auto-fix loop, max 2; `docs/verifier_prompt_templates.md` + `verification_protocol.md`). This reaches the holistic style layer (structure, sentence length, hedging, claim strength, reference format) that lint cannot. New `/style-pass` command + `docs/style_transform_protocol.md`.
- **Auto-trigger on intent** — a `UserPromptSubmit` hook (`scripts/hooks/style_intent.py`) detects "make it academic / 학술적으로 바꿔줘" and injects the style-pass protocol, so the transform fires without remembering the command. SessionStart now also surfaces the active Style Spec. Advisory + fail-open. Tests added.

### v1.0.3 (2026-06-20)

**Cross-runtime critical review + model selection**

- **Claude-CLI reviewer** — `scripts/critical_review.py --include-claude` shells out to the local `claude -p` (headless) so a non-Claude-Code caller (Codex or a plain shell) can pull in Claude's adversarial review. `OPENROUTER_API_KEY` is now only required when an OpenRouter model is actually requested. Documented in `docs/critical_review_protocol.md` + `AGENTS.md`.
- **Larger model pool + pick ~2** — `scripts/critical_models.txt` now offers MiniMax M3, GLM 5.2, Qwen3-Max, and DeepSeek V4 Pro; `/critical-review` presents them as individual `AskUserQuestion` options and recommends choosing ~2 (cost + blind-spot diversity), then runs `--models <selected>`.

### v1.0.2 (2026-06-20)

**Process enforcement + CLAUDE.md condensation**

- **Plan-first enforcement (hooks)** — `.claude/settings.json` adds committed hooks: a PreToolUse `Write|Edit|MultiEdit` gate (`scripts/hooks/enforce_gates.py`) that BLOCKS drafting a section without a completed/approved `drafts/.../draft_plan.md` (Rule 8) or creating an analysis script without a completed/approved `data/.../analysis_plan.md` (Rule 7), and a SessionStart hook (`scripts/hooks/session_contract.py`) that injects the workflow contract every session. Revisions are exempt; multi-paper subfolders handled; fails open; UTF-8 safe. (Windows `py`; macOS/Linux use `python3`.)
- **`/verify`** — `scripts/verify_all.py` runs check_citations + check_numbers (+ optional check_gate) in one command before recording a gate PASS, and forwards `--verify-hash` to keep documented freshness checks active. Hook and freshness-forwarding behavior is covered by regression tests.
- **CLAUDE.md condensed 808 → 696 lines (~14%)** — collapsed the Multi-Paper/Revision structure trees and the Phase-2 Notes / test-selection / style-priority / gate-placement duplicates into pointers to their canonical docs; no MUST-FOLLOW rule removed.

### v1.0.1 (2026-06-20)

**Post-release hardening + concision tooling**

- **Same-day hardening (code review + project audit)** — `check_gate.py` freshness now fails cleanly on non-file paths (directory/missing) instead of crashing, anchors relative paths on the repo `ROOT`, rejects blank/placeholder digests with a clear message, and reports `provenance_verified` / `provenance_unverified` in PASS output; Phase 8 verifier set aligned (Logic is Draft-only; Revision adds Revision-claims + Response-alignment) with `--require-check constraint` in the gate commands; "3 verifiers" corrected to "4"; Critical Rules renumbered 9/10/11; `lint_manuscript.py` skips nonexistent `.md` arguments (first lint tests added); `check_numbers.py` requires an explicit p-value (not any 0–1 proportion); `search_pubmed.py` evidence entries gain Evidence ID + Source Status; `failure_code` added to checker FAIL output; test suite expanded to 77 tests.
- **Concision Pass** — `docs/writing_guide.md` gains a journal word-limit compression pass (Phase 5): 10 Before→After patterns distilled from a senior English edit, plus an over-compression guardrail (keep primary-outcome definitions, statistical spec, eligibility, and key limitations in text or move to Supplement — never silently delete).

### v1.0.0 (2026-06-20)

**Verification hardening (superpowers-inspired)**

- **Gate freshness / provenance** — `check_gate.py` gains a `provenance:` block (sha256 of artifact/evidence/results), `--verify-hash LABEL=PATH` (fails a gate as *stale* when a verified file changed after PASS), and `--compute-hash PATH`. Closes the stale-PASS hole opened by parallel verification; backward compatible (opt-in flag). `review/gates/_TEMPLATE.GATE.md` and `docs/verification_protocol.md` (v0.2.0) document it; pytest coverage expanded to 70 tests.
- **Parallel verifiers + Constraint-first** — the four section-gate verifiers run concurrently against a frozen artifact; fixes prioritize Constraint (spec) violations; all PASSes are discarded and re-run after any edit (`docs/verification_protocol.md`).
- **STOP signals** — CLAUDE.md anti-rationalization table (§10) guarding the human-level shortcuts verifiers miss.
- **Socratic draft-plan brainstorming** — `docs/draft_plan_template.md` Step 0 (one question at a time; distinct from `/paper-debate`, feeds it as R0 prep), wired into CLAUDE.md Phase 3 + Rule 8.
- **Reviewer-response triage** — `docs/revision_guide.md` accept/partial/rebut posture per comment, tied to `[CHANGE]` + ghost-revision; Phase 8 verifier set aligned to include Constraint.
- **Command `use-when` lines** added to `.claude/commands/*.md`; TodoWrite documented as non-authoritative QC/gate tracking (CLAUDE.md Rule 4).

### v0.9.3 (2026-06-19)

**Co-author collaboration and multi-model critical review**

- Added **`/paper-debate`** (`docs/debate_protocol.md`, `.claude/commands/paper-debate.md`) — pre-writing Claude–Codex co-author debate for analysis plans, draft plans, argument structure, and reviewer responses; bounded rounds with consensus cap 3, debate logs under `review/debates/`, Claude-solo fallback.
- Added **`/critical-review`** (`docs/critical_review_protocol.md`, `.claude/commands/critical-review.md`) — post-writing adversarial review by any combination of a fresh Claude subagent, Codex, and OpenRouter models (default `minimax/minimax-m3`, `z-ai/glm-5.2`), merged and ranked by consensus × severity, reports under `review/critical/`.
- Added `scripts/critical_review.py` (OpenRouter caller; one model's failure is skipped, not fatal), `scripts/critical_models.txt` (externalized model list), and `scripts/critical_prompts/` (single-source adversarial prompts `manuscript.txt` / `response.txt` shared by the script, the Claude subagent, and Codex).
- Critical-review prompts framed at **senior peer-reviewer / editor-in-chief level** — design soundness, data-to-conclusion support, and publication-worthiness, not just surface defects.
- `build_prompt` uses `str.replace` (not `str.format`) so literal braces (JSON/LaTeX examples) in a prompt or target text cannot crash substitution; regression test added.
- Added **AI-Draft De-bloat** section to `docs/writing_guide.md` — strips AI tells (hollow `-ing` analysis, AI vocabulary, signposting) while excluding legitimately conflicting patterns (hedging/copula/passive).
- OpenRouter access via `OPENROUTER_API_KEY` in `.claude/settings.local.json` (gitignored); absent key skips OpenRouter and proceeds with the other reviewers.
- CLAUDE.md integrates both commands (Collaboration commands, Phase 2/3/4/8 debate prompts, Round 6 two-layer critical review, File Roles, structure trees).

### v0.9.2 (2026-06-18)

**Verification harness hardening** (bug fixes + doc consistency)

- `check_numbers.py`: no longer crashes on percentages (e.g. 42.5%); rejects p-values backed only by an unrelated value (e.g. a count of 0); handles thousands separators (1,234) and ignores ISO dates and inline `code` spans.
- `check_gate.py`: strips inline `# ...` comments so the documented gate template passes and round-overflow escalation works.
- Added `requirements.txt` (python-docx) and a `tests/` pytest suite (run with `pytest`).
- Docs: verifier set corrected to Constraint / Citation / Data / Logic (Revision adds Revision-claims and Response-alignment); response compiler description corrected (it reproduces formatting, it does not read a reference .docx).

### v0.9.1 (2026-06-18)

**Multilingual README and Author Response DOCX Completion**

- Synchronized English, Korean, Japanese, and Chinese READMEs with the verification harness scripts and DOCX response workflow.
- Added Author response Markdown template documentation and `compile_response_docx.py` usage.
- Added deterministic checker references for citation evidence, numeric grounding, phase gates, and revision claims.
- Added LLM verifier prompt-template documentation for hallucination control, redundancy control, logic checks, and revision alignment.

### v0.9.0 (2026-06-16)

**Verification Harness** — inline produce→verify→fix→re-verify gates (new `docs/verification_protocol.md`)

- Inline verification gates after each produce step (Phase 3/4/8) — replaces end-loaded manual QC with a produce→verify→fix→re-verify loop
- Verifier subagents: Constraint (instruction compliance), Citation (citation grounding vs evidence.md), Data (numbers vs results CSV), Logic (cross-section logic/redundancy); the Revision gate adds Revision-claims and Response-alignment
- Autonomous fix loop (max 2 retries) then user escalation
- `[EVID:author_year]` citation tags and results-CSV-as-single-source grounding
- Gate ledger (`review/gates/`) blocks progress until `status: PASS` is recorded
- `evidence.md` entries gain a Source Status field; Phase 6 QC lightened to a final-confirmation pass
- Programmatic citation checker: `python scripts/check_citations.py drafts/03_introduction.md --evidence knowledge/evidence.md`
- Programmatic number checker: `python scripts/check_numbers.py drafts/05_results.md drafts/table_1.md --results results`
- Programmatic phase gate checker: `python scripts/check_gate.py review/gates/phase_04_draft.GATE.md --artifact drafts/05_results.md --require-check constraint --require-check citation --require-check numbers --require-check logic --verify-hash artifact=drafts/05_results.md`
- Programmatic ghost-revision checker: `python scripts/check_revision_claims.py drafts/revision/REV1/response_letter_REV1.md --strict`
- LLM semantic verifier schema: `docs/verifier_prompt_templates.md` for logic, redundancy, semantic citation support, and revision-response alignment

### v0.8.1 (2026-06-16)

**Response Letter Formatting Rules** — `docs/revision_guide.md` internal version v0.3.0 → v0.4.0

- Reworked the response letter format to a minimal-formatting standard:
  - Bold only the words **"Comment x.x"** and **"Response"**; all other formatting removed (no headings, colors, indentation, tables, or bullet/numbered lists)
  - Quoted revised manuscript text is set in *italic*
  - Responses are written as prose (no numbered/itemized points), flowing thanks → position → rationale → action in a single paragraph
  - Revision locations use lead-in placement — state the location first, then quote the revised text (no trailing "(See ...)")
  - No hyphens or em-dashes
  - Persuasive, reviewer-convincing tone
- Added a **minimal change principle** for manuscript edits — make only the smallest sentence changes needed to address each comment, keeping revisions concise rather than verbose
- Updated the "during writing" checklist to match the new formatting rules

### v0.8.0 (2026-06-16)

**Style Workflow, Linting, and Agent Instructions**

- Promoted writing-style material into the top-level `Style/` workflow, separate from reference evidence under `knowledge/`.
- Added `Style/style_guide.md` for style-anchor extraction rules, PDF-to-MD mirror rules, and publisher generic filename handling.
- Expanded `Style/terminology.md` into the project terminology registry for preferred/forbidden terms across spine surgery, trials, AI/radiomics, and reporting contexts.
- Added `docs/drafting_protocol.md` and `docs/section_templates.md` to enforce outline → evidence-bound draft → style pass → QC drafting.
- Added `scripts/lint_manuscript.py` and updated draft/table templates so manuscript linting passes with `python scripts/lint_manuscript.py drafts --quiet` on Windows.
- Added `AGENTS.md` as agent bootstrap instructions, with `CLAUDE.md` as the authoritative source of truth.
- Updated `.gitignore` so copyrighted PDFs and private style-anchor summaries remain local, while public workflow files and examples remain commit-eligible.

### v0.7.1 (2026-05-15)

**Terminology & Template**

- Added `Style/terminology.md` — field-standard terminology registry for BESS/spine surgery
  - Correct vs incorrect usage for 60+ terms across: procedure names, instruments, outcome measures, study design, statistics, complications
  - Common mistake list (creatine phosphokinase vs creatinine kinase; assessor-blind vs double-blind; VAS vs NRS; etc.)
- Added `docs/draft_plan_template.md` — complete 10-item draft plan template
  - Claim→Citation Mapping tables (Introduction/Methods/Discussion)
  - Approval checklist (all 10 items must be complete before Phase 4)
- CLAUDE.md Phase 1: Added journals format check and Style anchor review at project setup
- CLAUDE.md: Updated File Roles table, Phase 3 workflow, and Quick Commands to reference template
- Fix: `profile/journals.md` citation examples corrected — TSJ now shows 6 authors before et al. (not 3); BJJ now lists all 8 authors without et al. (per BJJ policy)

### v0.7.0 (2026-05-14)

**Citation Quality & Style Consistency**

- Added `Style/` — own, landmark, and target-journal style anchors
  - 2018 Spine — Depression & chronic LBP cross-sectional (KNHANES)
  - 2020 Spine J — Biportal endoscopic vs microscopic laminectomy RCT
  - 2023 Spine J — Biportal endoscopic vs microscopic discectomy RCT
  - 2024 Neurospine — BESS safety profile: pooled analysis of 2 RCTs
  - 2025 Bone Joint J — ENDOBH multicentre RCT (6 hospitals)
  - Each file: full citation, key terminology table, methods boilerplate, key claims with data
- CLAUDE.md Rule 8: Added **Claim→Citation Mapping** as required item 10 in draft_plan.md
  - ~20 key claims mapped to citations before writing starts
  - Intro background (5–8), methods rationale (2–3), discussion comparisons (5–8)
- CLAUDE.md: Phase Completion Criteria 3→4 updated (9 → 10 required draft_plan items)
- Added `profile/journals.md` (local only, gitignored) — verified citation formats for 8 target journals
  - The Spine Journal: bracket [N], 6 authors then et al.
  - Spine (Phila Pa 1976): superscript, "(Phila Pa 1976)" required in citation
  - Bone Joint J: all authors listed, Vol-B(issue) format
  - Neurospine: superscript, et al. after 3 authors
  - Also: J Neurosurg Spine, Global Spine J, Clin Orthop Relat Res, Asian Spine J
- Added ORCIDs for 5 co-authors in `profile/authors.md` (local only, gitignored)

### v0.6.0 (2026-04-18)

**Writing Guide Major Refactor** — `docs/writing_guide.md` internal version v0.3.0 → v0.4.0

- **Role separation** between CLAUDE.md (orchestrator) and writing_guide.md (rules)
  - CLAUDE.md "Natural Academic Writing Style" section collapsed to pointer-only (~115 lines removed)
  - All writing style rules, tables, and examples consolidated in writing_guide.md
- **New section: Style Reference Tables** in writing_guide.md
  - Voice & Tense by Section (6 sections: Abstract/Intro/Methods/Results/Discussion/Conclusion)
  - Transition Words (but → nonetheless)
  - Verb Upgrades (showed → demonstrated)
  - Common Corrections (elderly → older adult, etc.)
  - Statistical Notation (italic *p*, en-dash for ranges, never *p* = 0.000)
  - Hedging Language (4-level guide: Strong/Moderate/Weak/Very weak for Discussion)
- **New section: Writing Principles (4 Pillars)** in writing_guide.md
  - Clarity, Conciseness, Objectivity, Consistency with expanded examples
- **General Principles expanded** with 6 new rules:
  - No bold text in manuscript body
  - Abbreviation define-once rule
  - Clinical findings as sentence subject (not statistical method)
  - No synonym mixing (dural tear ↔ durotomy, etc.) with draft_plan.md term selection
  - Numerical formatting consistency (decimals, units)
  - No sentence-initial numbers (spell out or restructure)
- **Results section**: added non-significant p-value omission guideline (primary outcome exception)
- **Discussion section**: three new subsections
  - No specific numbers/p-values (literature comparison exception)
  - No directional-trend framing for non-significant results
  - Neutral tone with banned exaggeration list
- **Tables section**: 2 new Tips
  - Methods Statistics vs Table footnote role separation
  - Supplementary Table for pre-specified sensitivity analyses

**Cross-file Consistency Fixes**

- CLAUDE.md Phase 2: explicit reference to `docs/statistical_analysis_guide.md` + `analysis_plan.md` required items (endpoint hierarchy, tests, multiple comparison, missing data)
- CLAUDE.md Phase 6 QC: per-round responsibility annotation (Claude / Dr. Editor / Dr. Statistician) with CRITICAL vs RECOMMENDED marking
- CLAUDE.md Phase 3→4 Completion Criteria: expanded to list all 9 `draft_plan.md` required items
- `docs/revision_guide.md`: new "QC Re-run for Revision" section with per-round re-run checklist and pre-submission checklist
- `docs/evidence_guide.md`: Search Log query examples updated to actual PubMed syntax (field tags `[tiab]`/`[MeSH]`, boolean AND/OR/NOT, quoted phrases)

### v0.5.2 (2026-04-15)

- Fixed cross-file inconsistencies across all documentation
- Updated figure format workflow: PNG for drafts (300 DPI), TIFF with LZW compression for final submission (600+ DPI), PPT/vector as options
- Updated `save_figure()` template: `draft=True` (PNG) / `final=True` (TIFF LZW) parameter split
- Added `review/reviewer_comments_REV{N}.md` to CLAUDE.md revision structure and File Roles table
- Fixed `analysis_plan.md` placeholder from `[FROM CLAUDE.md]` to user-friendly `[연구 설계 입력]`
- Aligned `revision_guide.md` file structure with CLAUDE.md (R1→REV1 naming convention)
- Added Round 4 template to `qc_guide.md` QC log and Final Sign-off
- Updated `statistical_analysis_guide.md` figure output format to include TIFF
- Updated `checklist_guide.md` figure submission requirements (TIFF LZW 600+ DPI)

### v0.5.1 (2026-04-15)

- Added Analysis Plan Mandatory (Critical Rule #7) — `analysis_plan.md` must be created and approved before running any statistical analysis
  - Per-paper analysis plans for multi-paper projects (`data/paper{N}_xxx/analysis_plan.md`)
  - Required contents: research questions, inclusion/exclusion criteria, variable definitions, test selection rationale, significance level
- Added Draft Plan Mandatory (Critical Rule #8) — `drafts/draft_plan.md` must be created and approved before drafting any sections
  - Required contents: key message, tone/voice, essential references, evidence gaps, table/figure plan, introduction/discussion outlines, limitation points
  - Per-paper draft plans for multi-paper projects
- Added Model Selection by Phase (Critical Rule #9) — cost-efficient model guidance
  - Opus recommended: Analysis Plan, Draft Plan, Revision (strategic phases)
  - Sonnet default with Opus optional: Drafting, Style Polish, QC (plan-guided execution)
  - Plan Mode (`/plan`) recommended for Draft Plan creation
- Workflow phases renumbered (7 → 8 phases): added Phase 3 (Draft Plan) between Analysis and Drafting
- Updated Phase Completion Criteria with draft_plan.md approval gate

### v0.5.0 (2026-04-14)

- Enhanced QC Round 2 (Reference Verification) with 4 new sub-checks:
  - 2.5 Placeholder Reference Detection — detect fake/temporary citations ([ref1], [TBD], [X], etc.)
  - 2.6 Order of Appearance Check — verify citation numbering follows Vancouver style order
  - 2.7 Reference Format Consistency — check bibliographic style uniformity across all references
  - 2.8 Citation Distribution Check — section-wise citation balance, self-citation rate, recency
- Strengthened Reference List Integrity (2.4) — added number continuity and duplicate number checks
- Updated QC Log template with Round 2 enhanced sections
- Added File Versioning rules (Critical Rule #5) — date-based default (`_YYMMDD`), `_v1`, `_REV1`, `_FINAL`
- Added Multi-Paper Organization (Critical Rule #6) — per-paper subfolders for data, results, drafts, output, review
- Added Multi-Paper Project structure diagram (shared docs/knowledge/scripts, separate per-paper folders)
- Added Revision folder structure — `drafts/revision/REV{N}/`, `output/revision/REV{N}/`
- Added Phase 7 (Revision) to Recommended Workflow with QC re-run requirement
- Updated Phase Completion Criteria with Submit → Revision path
- Updated File Roles table with revision folder entries

### v0.4.0 (2026-04-09)

- Added `docs/revision_guide.md` - Reviewer response and revision guide
- Added `docs/figure_guide.md` - Publication-quality figure generation guide
- Added `drafts/00_cover_letter.md` - Concise cover letter template
- Updated CLAUDE.md: project structure, file roles, Quick Commands for revision and figures
- Removed Spine GraphRAG project-specific references from project structure

### v0.3.0 (2026-03-09)

- Major rewrite of `docs/statistical_analysis_guide.md` (v0.2.1 → v0.3.0)
  - Statistical Parsimony, Analysis Hierarchy, Clinical Significance, Subgroup Analysis, Sensitivity Analysis
  - Methods Statistical Section Checklist (10 mandatory items per ICMJE/SAMPL)
- Updated `docs/writing_guide.md`, `docs/expert_roles.md`, `docs/qc_guide.md` for statistical consistency

### v0.2.5 (2026-03-09)

- Added `scripts/search_pubmed.py` - PubMed search tool using NCBI E-utilities API (no MCP, no external packages)
- Added slash commands: `/search-evidence [query]`, `/import-doi [doi]`

### v0.2.4 (2026-03-04)

- Added `.gitattributes` for LF line ending normalization
- Added `.gitignore` rules for `.DS_Store`, local settings, IDE config

### v0.2.3 (2026-02-15)

- Added `docs/docx_guide.md` for DOCX conversion rules
- Date-suffixed output files, separate title page and table DOCX files

### v0.2.2 (2026-02-10)

- Separated evidence guide from evidence registry
- Added `docs/evidence_guide.md` with detailed summarization instructions

### v0.2.1 (2026-02-07)

- Various structural fixes and template improvements

### v0.2 (2026-02-03)

- Added Statistical Analysis Guide
- Added Table/Figure/Results redundancy prevention rules

### v0.1 (Initial)

- Basic project structure
- Writing guide, expert roles, checklists, QC guide
