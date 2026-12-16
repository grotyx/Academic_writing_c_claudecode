# ManuWright user manual (v2.9.10)

This manual walks through one paper from an empty folder to a signed DOCX package, using the commands and outputs of a real end-to-end run on synthetic trial data (2026-09-30). Academic writing mode (section 6), evidence strength and the reference audit (section 3) and the letter-blind revision re-review (section 11) are v1.9.0 features. Rules live in [WORKFLOW.md](../WORKFLOW.md); command details in [harness_guide.md](harness_guide.md). Korean: [manual.ko.md](manual.ko.md).

Screenshots are renders of the terminals' text captured during that run (the session had no macOS screen-recording permission), so they show what the tools printed; a few long outputs are abridged and say so. The images in section 6, the claim-strength image in section 8 and the images in section 11 come from a second run with v1.9.1 in a new paper folder (2026-10-07); grey `#` lines are annotations added for the reader.

![ManuWright pipeline](images/manual/01_pipeline_overview.png)

## At a glance

| You get | How it is enforced |
|---|---|
| No writing before an approved plan | Agent hooks (Claude Code, Codex) and `manuwright verify` |
| Every citation from a registered, verified source | `knowledge/evidence.md` + `manuwright citations`; sources from PubMed or your Obsidian library |
| Every number from your data | `results/*.csv` + `manuwright numbers` + result bindings (155 in the demo) |
| A reporting checklist that is really complete | Official CONSORT/STROBE/PRISMA/CARE checklist, checked by an independent reviewer |
| Review by other models, never only by the writer | Any mix of Codex, Antigravity, opencode, Muse, Claude and OpenRouter models |
| A package that matches what was reviewed and signed | sha256 snapshots; any change makes reviews and sign-off stale |
| Prose in medical-journal register, not chatbot register | Academic writing mode: section cards + a prose check after every edit (section 6) |
| No wording stronger than the evidence | `Claim Strength` in evidence.md + `manuwright claim-strength` (sections 3 and 8) |
| No retracted papers or wrong DOIs | `manuwright search audit` (section 3) |
| A revision re-review the response letter cannot steer | `manuwright blind-review` (section 11) |

## Quickstart

```sh
uv tool install manuwright
# or: pip install manuwright  |  a pinned tag: uv tool install git+https://github.com/grotyx/Academic_writing_c_claudecode@v1.11.27
manuwright agents install                       # plugins/skills for your agents; offers Obsidian
manuwright init my-paper && cd my-paper
manuwright target                              # this paper: target journal + Word style (menus)
manuwright search "your topic" --max 10         # or: manuwright evidence import-obsidian <citekey>
#  write data/analysis_plan.md -> author approves -> manuwright record-approval ...
#  analysis scripts -> results/*.csv -> tables;  drafts/draft_plan.md -> approval
#  draft sections with any agent ("write the Introduction": the academic style card comes with it)
manuwright style learn ~/papers/good              # (optional) learn the style of 3+ good papers
manuwright verify --project project.json --profile draft
manuwright claim-strength drafts                  # wording stronger than the evidence
manuwright search audit                           # recheck references: retractions, DOIs
manuwright packet --project project.json        # independent semantic review
manuwright critical-review --target drafts/05_results.md --out review/critical
manuwright verify --project project.json --profile submission
manuwright build --project project.json
```

## 1. Install and check

The easiest way, for a first-time user, is the one-line installer: it asks which AI you subscribe to (1 Claude, 2 ChatGPT, 3 Google Gemini; several allowed) and installs only those tools (Claude Code, Codex, Antigravity), then installs and connects the rest (uv, Node.js, ManuWright, VS Code + the matching extensions, Obsidian + RefWright with a new library vault) and opens a first paper folder in VS Code. Afterwards: in Obsidian click "Trust author and enable plugins" and keep Obsidian open; in VS Code trust the folder and sign in to each AI you chose (the Claude or Codex icon; for Antigravity, type `agy` in VS Code's terminal). Anything already installed is skipped, except that a Node.js older than 18 is left in place and a current one is added beside it, and a newer ManuWright is never downgraded. On Windows, run it in a normal (not administrator) PowerShell; it has been tested on a real PC.

```sh
# macOS: Terminal
curl -fsSL https://raw.githubusercontent.com/grotyx/Academic_writing_c_claudecode/v1.11.27/install/install.sh | bash
```

```powershell
# Windows: PowerShell (not as administrator)
[Net.ServicePointManager]::SecurityProtocol='Tls12'; iex ([Text.Encoding]::UTF8.GetString((iwr https://raw.githubusercontent.com/grotyx/Academic_writing_c_claudecode/v1.11.27/install/install.ps1 -UseBasicParsing).RawContentStream.ToArray()))
```

Step by step instead:

```sh
uv tool install manuwright
# or: pip install manuwright  |  a pinned tag: uv tool install git+https://github.com/grotyx/Academic_writing_c_claudecode@v1.11.27
manuwright doctor                  # python_supported, hooks.ok, warnings
manuwright agents install --dry-run
manuwright agents install          # Claude Code, Codex, Antigravity, opencode, Muse
```

`agents install` also offers the optional Obsidian library (section 3b). Restart Claude Code after installing or updating the plugin. The first Codex session in a folder asks you to trust the plugin hooks: choose "Trust all" for the five ManuWright hooks. Template users (no install) run the same engine as `python -m harness ...` and `python scripts/<tool>.py ...` inside the cloned repository.

## 2. Start a paper

Run this in your own folder, such as Documents. On Windows, open PowerShell normally, not as administrator: an administrator PowerShell starts in `C:\Windows\System32`, and `init` refuses to put a paper there (v1.9.9).

```sh
cd ~/Documents
manuwright init my-paper
cd my-paper
```

`init` creates `project.json`, `data/analysis_plan.md` and `drafts/draft_plan.md` (templates, not approved), `knowledge/evidence.md`, the agent rule files (`AGENTS.md`, `CLAUDE.md`) and empty `results/`, `review/`, `output/`. It never overwrites a file and never approves anything. Keep real manuscripts in a private folder, not in a public clone of the template.

Put the data in `data/` (for example `data/raw_data.csv` or `.xlsx`).

## 3. Register evidence

```sh
manuwright search "minimally invasive versus open lumbar fusion randomized" --max 8
manuwright search fetch 31476471 34602458 --format evidence
```

Copy the entries into `knowledge/evidence.md` and fill the summary fields from what you actually read. Mark `Source Status: abstract-only` until you have read the full text. Only IDs registered here can be cited, as `[EVID:miller_2020_pmid31476471]`. The example entry in a new paper's evidence.md is a comment and does not count as registered.

**Evidence strength.** For each entry, record how far that paper lets you go. Entries printed by `manuwright search` carry both fields.

```text
- **Claim Strength:** observed           (speculative | observed | supported | strong)
- **Allowed Wording:** was associated with
```

| Value | Typical evidence | Wording it allows |
|---|---|---|
| `speculative` | Hypotheses, case reports, expert opinion | may, suggest |
| `observed` | Observational studies (cohort, case-control) | was associated with, observed, reported |
| `supported` | Consistent observational studies, small RCTs | showed, reduced, improved |
| `strong` | Large RCTs, meta-analyses | up to demonstrated, prevents |

The author decides the value. The `claim-strength` check in section 8 uses it; an entry left blank is not checked.

**Recheck before submission.** `manuwright search audit` re-fetches every entry with a PMID or DOI from PubMed, compares title, first author, year and journal, and flags retractions, expressions of concern and errata. It fails when an entry is retracted, points to a different paper, or has a DOI that PubMed does not know (check that one at doi.org; journals outside PubMed land here too). Entries with neither PMID nor DOI are listed as unchecked. It needs an internet connection. In chat: "recheck my references".

### 3b. Your Obsidian library (optional, recommended)

If you keep references in Obsidian with the plugin "RefWright" (PubMed import, AI summaries, citekeys), every agent can search that library while it writes. ManuWright never requires it.

**Install the plugin** (skip if you already have it). `manuwright agents install` offers this when the plugin is missing; or run it yourself. It downloads the latest release into the vault you pick, enables it and, if you agree, turns on MCP access. Obsidian itself must be installed and the vault created once in Obsidian. The first time Obsidian opens that vault it asks whether to trust its plugins; allow it.

![Installing the Obsidian plugin](images/manual/42_obsidian_install.png)

**Connect it to your agents.** `connect` asks first, skips agents that are already connected, uses each agent's own `mcp add`, and backs up any JSON settings file it edits (opencode, Muse).

```sh
manuwright obsidian status
manuwright obsidian connect            # --dry-run shows the commands, --only picks agents
```

![Connection status](images/manual/40_obsidian_status.png)

![Connecting agents (dry run)](images/manual/41_obsidian_connect.png)

In the demo run, Codex, Muse and opencode read the library over MCP (22,622 indexed chunks); Claude Code was already connected. Antigravity asks permission for MCP tools, which headless mode cannot grant; allow the first call in an interactive session. Obsidian must be open with MCP enabled while agents use it.

![Agents reading the library over MCP (abridged)](images/manual/44_obsidian_mcp_agents.png)

**Bring a reference into the paper.** The library is for discovery; only `knowledge/evidence.md` entries can be cited. Import by citekey: the CSL fields become the citation, the plugin's AI summary fills the summary fields, the citekey becomes the `[EVID:id]`, and the status starts as `abstract-only`. Check the summary against the paper before you rely on it.

```sh
manuwright evidence import-obsidian kirtley1985influence
```

![Importing an Obsidian reference](images/manual/43_obsidian_import_evidence.png)

## 4. Analysis plan, approval, analysis

1. Write `data/analysis_plan.md`: research question, population, variables, statistical methods, significance and multiplicity, missing data.
2. The author reads it and approves it, either by ticking `- [x] 사용자 승인 완료`, or by saying so in chat ("승인"). For a chat approval the agent runs `manuwright approve data/analysis_plan.md --kind analysis --approved-by "Author name" --quote "승인"`, which ticks the box, writes who/when next to it and records the hashed receipt with the quote. An agent never approves on its own.
3. Build the paper's analysis environment once (needs `uv`): `manuwright env`. It creates a uv-managed Python 3.12 with `data/requirements.txt` (pandas, numpy, scipy, statsmodels, matplotlib, openpyxl by default) in `~/.manuwright/envs/<paper>`, outside cloud-synced folders, and writes exact versions to `data/environment.lock.txt` for the Methods section. Run scripts with `manuwright run data/py/01_descriptive.py`. A broken system, Homebrew or pyenv Python does not matter.
4. For a box you ticked yourself, record the decision:

```sh
manuwright record-approval data/analysis_plan.md --kind analysis \
  --approved-by "Author name" --decision-reference "Meeting 2026-09-30"
```

Until then, agents cannot create analysis scripts:

![Plan-first gate](images/manual/04_plan_first_gate.png)

5. Write the scripts in `data/py/`, write every number to `results/*.csv`, and render tables from the CSVs (never type numbers into tables). Then check:

```sh
manuwright numbers drafts/table_1.md drafts/table_2.md     # 50 tokens, 0 failures in the demo
```

A wrong value is caught with the closest true value and its location:

![Number check](images/manual/05_numbers_catches_wrong_value.png)

6. **Figures from results (v1.10.1).** A forest plot, bar chart or line chart can be drawn straight from a results CSV, so the figure cannot drift from the numbers. Write a small spec next to the figure and draw it (matplotlib comes with `manuwright env`):

```json
{"kind": "forest", "csv": "results/table3_regression.csv",
 "label": "variable", "estimate": "or", "low": "ci_low", "high": "ci_high",
 "reference": 1, "log": true, "annotate": "or_ci",
 "xlabel": "Odds ratio (95% CI)", "width": "single", "out": "drafts/figures/figure_2.tiff"}
```

```sh
manuwright figure drafts/figures/figure_2.json          # draws figure_2.tiff + figure_2.tiff.provenance.json
manuwright figure --check drafts/figures/figure_2.json  # still current?
```

Bar and line charts take `x`, `y`, optional `series` and `low`/`high`; `rows` picks and orders rows. Only CSV values are plotted (no statistics, no rounding); `annotate` prints a CSV column as written. Size, resolution and font come from `"figure_style"` in project.json (defaults 85 mm single column, 174 mm double, 600 dpi, Arial 8 pt: defaults, not a journal's rule). `"preset"` sets the look: `prism` (default: bold axes set slightly apart, filled bars with black outlines), `nejm` (thin axes, light grid, muted colours) or `grey` (black and greys for greyscale print). The preset changes appearance only, never the plotted values. Changing the preset, or upgrading from v1.10.1 (which had no presets), makes `verify` report `figure_style changed` until you redraw. The format follows the file suffix (.tiff LZW, .png, .pdf, .eps). List the image under `"figures"`; `verify` then fails it when the CSV, the spec, the figure style or the image changed after drawing. A figure not drawn from results (flow diagram, Kaplan-Meier curve from the analysis script, photograph) needs a reason in `"figures_unbound"` for revision and submission. Look at every figure yourself: the check proves where the values came from, not that the chart says the right thing.

## 5. Draft plan and approval

Fill `drafts/draft_plan.md`: key message, tone, terminology decisions, essential references, evidence gap, claim-to-citation map, table/figure plan, introduction and discussion outlines, limitations, word counts. The author approves it the same way:

```sh
manuwright record-approval drafts/draft_plan.md --kind draft --approved-by "Author name" --decision-reference "..."
```

If the plan chooses a term that the engine registry forbids (the demo used "MIS"), give the paper its own registry: copy the engine's `Style/terminology.md` into the paper's `Style/`, edit the row, and set `"terminology": "Style/terminology.md"` in `project.json`. Both `verify` and the edit-time lint hook then use it.

## 6. Academic writing mode

This makes the agent write in the register of medical journals from the first draft. It is on by default and works only inside a paper folder (one made by `manuwright init`); in other projects it does nothing.

**Where the targets come from.** 33 openly licensed original articles from JAMA Surgery, JAMA Network Open, Lancet, BMJ and Nature, published 2019 to 2022 (before generative AI, about 179,000 words), were measured. The engine ships only numbers and short phrases shared across journals, never paper text (`docs/academic_style/reference_profile.json`).

| Measured | Example |
|---|---|
| Mean sentence length by section | 22 to 24 words in Methods and Results, 27 to 28 in Introduction and Discussion |
| Passive voice by section | Methods 63%, Results 24%, Introduction and Discussion about 30% |
| Verb choice | "used" 345 times against "utilized" once; "showed" about 5 times as often as "demonstrated" |
| Never used | delve, underscore, showcase, leverage, "it is worth noting", "plays a crucial role" |

**How it works.**
1. At session start the core card goes to the agent; it goes in again after the conversation is compacted, and to subagents.
2. A drafting request ("write the Introduction") brings that section's card: moves, phrasebank, model paragraphs, measured targets. To read one yourself: `manuwright style card introduction`.
3. After every edit to a manuscript section (`drafts/01_` to `07_`) the prose findings appear with line numbers.

![The section card that "write the Introduction" brings](images/manual/60_section_card.png)

![The academic prose check after each edit](images/manual/61_prose_check.png)


*MUST FIX* items are AI register absent from the measured papers, contractions, bold in running text and chat residue: fix them. *consider* items are suggestions (long sentences, "crucial", "Notably" and the like); keep the wording when it is deliberate. A plain paragraph saying the same thing gets no findings.

**Using it from chat.** No commands to memorise.

| Say | What happens |
|---|---|
| "write the Introduction", "rewrite the Discussion", "suggest titles" | The agent reads that section's card and writes |
| "fix them" | The findings are fixed |
| "make this paragraph academic" | `/style-pass` rewrites it, then checks that no fact changed |
| "learn my style from this folder" | `manuwright style learn <folder>` |
| "learn from my edits" | `manuwright style edits` proposes rules |
| "check for overclaiming" | `manuwright claim-strength drafts` |
| "academic mode strict" / "academic mode off" / "academic mode on" | Switches the mode (for every paper) |

The switch reacts only to a short request that starts with "academic mode" (or "학술 모드"). A question ("what happens if academic mode is off?") or a statement ("I turned academic mode off") changes nothing.

**Three modes.** `manuwright mode` shows the current one.

| Mode | What it does |
|---|---|
| `academic` (default) | Cards, and findings reported after each edit |
| `strict` | A write whose new text has a *MUST FIX* finding is blocked until it is rewritten |
| `off` | No cards or prose findings; the terminology check still runs |

![Strict mode blocks the write](images/manual/62_strict_block.png)

**Adding your style or your target journal's (optional).** Put 3 or more good papers (your own, landmark papers in your field, recent papers from the target journal; PDF, DOCX, MD or TXT) in one folder.

```sh
manuwright style learn ~/papers/good
manuwright style status
```

Sentence length, passive voice, hedging, signature phrases and model paragraphs are measured per section and added to every card. The result lives only in `~/.manuwright/library/writing/profile/` and never goes into a paper folder or git. With fewer than 3 papers it is shown on the cards for reference but does not change the checks. A run that finds no usable paper keeps what was learned before.

**Learning from your edits (optional).** After you edit an agent's draft:

```sh
manuwright style edits --git HEAD~1          # with git; otherwise: manuwright style edits ai_draft.md my_edit.md
```

Repeated word substitutions and deletions are proposed in `Style/pending_style_rules.md` (P0 = 2 or more times). Only the rules you tick move into `Style/terminology.md` with `manuwright style edits --apply`, and the checks enforce them from then on. Approve one in chat ("keep the demonstrated rule") and the agent ticks exactly that rule; it never picks on its own.

**Rewriting keeps the facts.** `manuwright style preserve original.md rewritten.md` fails if any `[EVID:id]`, number, *p* value or Table/Figure reference changed. `/style-pass` runs it for every section.

**Values that change places.** Since v1.10.11 the same numbers and citations in a new order ("group A 10, group B 20" rewritten with 10 and 20 exchanged) are reported as REVIEW (exit 1): check that each value still belongs to its group, then accept.

**Paragraph flow.** `manuwright style learn` also measures the order of paragraph moves in your papers (Introduction: background, gap, aim; Discussion: principal finding, comparison, mechanism, strength, limitation, implication, conclusion). The section card shows it, for example "principal -> comparison -> mechanism -> limitation -> conclusion (that order in 4 of 5 papers)", and `manuwright style flow drafts/06_discussion.md` lists the draft's moves, what is missing and which pair is out of order. Without a learned corpus it compares with the core order. It is advice from word cues, not a gate.

## 7. Drafting with several agents

Each agent gets one section, the same rules, and the checks to run before it finishes. The prompt used in the demo:

```text
Read AGENTS.md, drafts/draft_plan.md, data/analysis_plan.md, results/*.csv, drafts/table_*.md, knowledge/evidence.md.
Write ONLY drafts/05_results.md. Cite only [EVID:id] from evidence.md. Use only numbers from the results/tables.
The primary endpoint was not significant; never call it a trend. When done run
manuwright numbers drafts/05_results.md and manuwright citations drafts/05_results.md and fix until they pass.
```

| Agent | Section in the demo | What happened |
|---|---|---|
| Codex | Methods | Citation check PASS. Kept the plan's term "MIS" despite the lint warning (fixed in v1.8.6). |
| Antigravity (`agy`) | Results | 41/41 numbers PASS. Asks permission for every file read; approve reads inside the paper folder. |
| Muse | Introduction | Citation check PASS. |
| opencode | Discussion | Citations PASS; 10 number "failures" were literature values, all present in the cited abstracts. |

![Codex writing Methods](images/manual/10_codex_methods.png)

![Antigravity writing Results](images/manual/11_agy_results.png)

![opencode writing Discussion](images/manual/13_opencode_discussion.png)

Discussion and Introduction contain numbers from other papers. Exempt those files from result-number checking with a reason, and let the semantic review check them against the cited evidence (section 8).

Only Claude Code and Codex have hooks that block a write without an approved plan. In Antigravity, opencode and Muse, `manuwright verify` is the gate.

## 8. Verify the draft

`project.json` for the demo (abridged):

```json
{
  "artifacts": ["drafts/01_title.md", "drafts/02_abstract.md", "drafts/03_introduction.md", "drafts/04_methods.md",
                "drafts/05_results.md", "drafts/06_discussion.md", "drafts/07_conclusion.md"],
  "tables": ["drafts/table_1.md", "drafts/table_2.md"],
  "abstract": "drafts/02_abstract.md",
  "numeric_artifacts": ["drafts/02_abstract.md", "drafts/05_results.md", "drafts/table_1.md", "drafts/table_2.md"],
  "numeric_exemptions": {
    "drafts/03_introduction.md": "Literature values; checked against cited evidence in semantic review.",
    "drafts/04_methods.md": "Design parameters (sample size, alpha, follow-up), not results.",
    "drafts/06_discussion.md": "Literature values from cited abstracts plus restated results."
  },
  "terminology": "Style/terminology.md",
  "review_sources": ["results/table1_baseline.csv", "results/table2_outcomes.csv", "results/group_counts.csv"]
}
```

```sh
manuwright verify --project project.json --profile draft
```

![Draft profile PASS](images/manual/20_verify_draft_pass.png)

Lint findings count as failures (en dashes, `p` formatting, too many numbers in the Discussion, forbidden terms). Fix them in the text; do not weaken the registry. The P value notation follows the target journal (v1.10.0): AMA-style journals (AMA, J Neurosurg Spine, Global Spine J presets) write `P = .02` with no zero before the decimal point, as the AMA Manual of Style requires; the other presets write `P = 0.02`. *p* and *P* are both fine.

**Numbers that are not results.** A follow-up time point ("12 months"), a software version ("Python 3.12") or the cohort size in Methods is not a result, but the number check would look for it in `results/*.csv`. Exempt the phrase, not the whole file (v1.10.0):

```json
"numeric_allow": [
  {"text": "12 months", "reason": "follow-up time point"},
  {"artifact": "drafts/04_methods.md", "text": "Python 3.12", "reason": "software version"}
]
```

Only a number inside that exact phrase is skipped: in "At 12 months, 12 patients improved" the second 12 is still checked. Every entry needs a reason; `verify` lists how many numbers were exempted and fails on an entry that matches nothing, and editing the list makes reviews stale. File-wide `numeric_exemptions` remain for literature values in the Introduction and Discussion.

Before submission, run two more checks.

```sh
manuwright lint --academic drafts      # the academic prose check over the whole manuscript (same as section 6)
manuwright claim-strength drafts       # is a cited sentence stronger than its evidence (section 3)?
```

![The overclaim check](images/manual/63_claim_strength.png)

Each sentence is graded by its strongest verb: hedged (may, suggest) < associative (was associated with) < directional (showed, reduced) < causal (demonstrated, caused). Negative findings ("showed no difference", "failed to demonstrate benefit") do not count as strong claims. The check reads verbs, so the author makes the final call.

**More checks, one at a time.** `verify` runs the ones the profile needs; these help while you fix a section (`manuwright <tool> --help` lists each tool's options):

| Command | What it checks |
|---|---|
| `manuwright crossrefs drafts/*.md` | Every Table and Figure is cited, cited in order, and exists |
| `manuwright abbreviations drafts/*.md` | Each abbreviation is defined at first use (abstract and body separately) |
| `manuwright abstract drafts/05_results.md` | Every number in the abstract also appears in the body |
| `manuwright coverage drafts/*.md` | Citations per sentence, unknown `[EVID:id]`, planned citations never used |
| `manuwright response-coverage <letter> --comments <file>` | Every reviewer comment has a real response (revision) |
| `manuwright extract-claims <file>` / `evidence-table <file>` | The cited claims of a draft; a comparison table of studies |

## 9. Independent semantic review

Deterministic checks prove that a number exists in your data and that a citation exists in your registry. They cannot tell whether the sentence means the right thing. For that, build a packet and give it to a different model or a human:

```sh
manuwright packet --project project.json
```

The reviewer writes `review/semantic_review.json` (status, reviewer, `method: independent`, six checks, findings, and the packet's `dependencies` verbatim). In the demo, Codex found 13 problems no checker could see, for example "baseline characteristics were balanced" when baseline ODI was 50.6 vs 46.8, a Tian 2013 citation carrying details its abstract does not contain, and a decompression-only MCID used to judge a fusion trial.

![Round 1 review](images/manual/30_codex_semantic_review.png)

Fix, rebuild the packet, review again. Rule 9 allows two automatic rounds; after that the decision goes to the author. In the demo, round 2 resolved 12 of 13 findings; the remaining one (the allocation mechanism could not be verified from the packet) was escalated.

![Round 2 review](images/manual/31_codex_semantic_review_round2.png)

Any change to a manuscript file, plan, CSV or the engine makes an existing review stale; rebuild the packet and review again.

### 9b. Multi-model critical review

The semantic review above is the gate. A critical review is extra pressure from several reviewers at once. Choose any agents and any models; set your usual mix once:

```sh
manuwright config set main-model claude-opus-5-5          # the model that writes
manuwright config set review.reviewers codex,opencode,muse,agy,openrouter
manuwright config set review.opencode-model opencode-go/kimi-k3
manuwright config set review.openrouter-models deepseek/deepseek-v4-pro,qwen/qwen3.7-max
manuwright critical-review --target drafts/05_results.md --out review/critical
# one-off mix:  --reviewers codex,agy:<model>,openrouter:<model id>
```

With nothing configured, Codex and Antigravity on your computer do the review, except one from the company of the AI that writes; the first run names where the text would go and waits for your yes (`--yes`). Codex uses GPT-6.2-Sol and Antigravity Gemini 4 Neon (change with `review.codex-model`, `review.agy-model`). With only one of them, a second model of it joins (GPT-6.2-Astra or Gemini 4 Carbon), so one subscription gives two opinions without an API key; reviewers from one company are noted as less independent in `run.json`.

The section gates can be verified the same way, by a model other than the writer. Claude writes, Codex checks:

```sh
manuwright critical-review --target drafts/05_results.md --role verifier --writer claude --out review/verifier \
  --context drafts/draft_plan.md --context data/analysis_plan.md --context knowledge/evidence.md --context results/table2.csv --context drafts/table_2.md --context Style/terminology.md --context CLAUDE.md
```

It returns the four verifier verdicts (constraint, citation, data, logic) in the gate format; the agent copies them into `review/gates/` with `verifier_model: codex:gpt-6.2-sol`, fixes what failed and runs it again. In a test on a one-sentence synthetic Results paragraph, Codex and Antigravity both returned the four verdicts in 1.5 to 2.5 minutes and both caught the same faults (a citation attached to the study's own estimate, "improved more" without a time point).

Local reviewers run in an empty temporary folder in read-only or plan modes, so they never touch the paper. A reviewer that uses the main writing model is marked `not_independent`. Text sent to OpenRouter models leaves your machine: get the author's consent first. In the demo, eight reviewers returned full reviews; all rejected the paper, correctly, because it is a software test with synthetic data.

![Eight reviewers](images/manual/45_multi_reviewer_run.png)

### 9c. Journal fit and journal suggestions

Before submitting, check the paper against one journal, or find the journals that publish similar work. In chat: "Spine J 에 맞는지 봐줘", "어느 저널에 투고할까?", "is it a fit for Spine J?".

```sh
manuwright journal profile "Spine J" --url <the journal's Aims & Scope page>   # once per journal
manuwright journal fit "Spine J" --query "oblique lumbar interbody fusion spondylolisthesis"
manuwright journal suggest --query "..." [--review]
```

- **Profile.** A journal's aims and scope, article types, limits (abstract words, main-text words, references, tables and figures) and requirements, copied from its official pages, are kept in `~/.manuwright/library/journals/<journal>.md` and reused for every paper. Many publishers block automated reads, so your agent reads the page and fills the profile, shows it to you, and marks it `verified_by_author: yes` only when you confirm. Reviewers use only the profile for journal policies.
- **Fit.** `fit` (default: the journal set with `manuwright target`) counts what the journal published on this topic in the last 5 years and lists the recent titles, compares the manuscript with the profile's limits (OVER is flagged; the sections and tables come from `project.json`, so `drafts/paper1_x/` and revision folders are measured), then your saved reviewers judge it as that journal's editor: scope fit, article type, overlap with its recent papers, requirements, what the editor would ask for, and a verdict FIT / BORDERLINE / NOT A FIT. `--no-review` stops before the reviewers.
- **Suggest.** `suggest` ranks the journals that published the most similar papers (counts, share, latest year) and marks the ones in your `profile/journals.md`; `--review` asks the reviewers to rank the fit. Counts show where similar work appears, not a journal's rank; impact factors are not used.
- **Your journal list.** Built on this computer (v1.9.11) from the public SCIE ranking table (compbio.sookmyung.ac.kr/~journal, newest year) and kept in `~/.manuwright/library/journals/list.md`, so every paper uses it, the ones `manuwright init` makes later included; `manuwright setup` offers it once.
  - `manuwright journal list --build` detects your field: it reads the PMIDs in your paper's `evidence.md` (inside a paper; from setup, every registered paper) and the target journals, finds those journals in the table, takes their main JCR categories and, for a broad category (over 150 journals, such as Surgery or Clinical Neurology), keeps only titles with the words your journals share. Then it keeps the journals in the top 50% of each category. The reference PMIDs go to NCBI only after you say yes (a question in the terminal or in setup, or `--send-pmids` for agents); without it only the target journals count.
  - Or choose: `--preset ortho-neuro|ortho|neurosurgery`, or any categories with optional title words: `--category ORTHOPEDICS --category "SURGERY:neurosurg,spine"`; `--exclude dental,maxillofacial`; `--group "Spine=spine,spinal"` names groups; `--top 25` for the top quarter. `manuwright journal list --categories neuro` lists the category names.
  - Adjust one journal: `--add "World Neurosurg" --group Neurosurgery`, `--remove "Cureus"`. The settings are saved in the list, so the next `--build --replace` (a new ranking year) repeats them. `--build` never replaces an existing list (yours, imported or edited) without `--replace`; the earlier list stays as `list.md.bak`, and an older, different backup is kept under a dated name. `--import <file>` takes a list you made yourself.
  - `suggest --mine` counts the topic in every journal of the list and ranks only those; `fit` and `suggest` show where a journal sits ("Spine: top 9.88% Orthopedics"). The ranking data is downloaded on your computer and never shipped with ManuWright.
- Results go to `review/journal/<run>/` (report, packet, one file per reviewer). Only the search terms go to PubMed; the manuscript goes only to your chosen reviewers. The check is advisory, like the critical review.

## 10. Submission

```sh
manuwright verify --project project.json --profile submission
```

![Submission profile BLOCKED](images/manual/21_verify_submission_blocked.png)

Submission additionally needs:

- `result_bindings`: every number in the numeric artifacts bound to a CSV cell with its outcome, group, time point and unit.
- `semantic_review` with status PASS and no open findings.
- `human_signoff`: a real person's decision, with a reference.
- `ai_usage`: which AI tools did what, reviewed by a person. Since v1.10.4 each tool can carry `use` (writing, references, research, figure, grammar), `purpose`, `version`, `developer` and a `prompts` log (listed under `dependencies`; not copied into the build, nor into the review packet unless you select it in `review_sources`). `manuwright disclose` prints proposed wording for the author: the declaration (built at the end of the manuscript, immediately before the references, as the [Elsevier policy](https://www.elsevier.com/about/policies-and-standards/generative-ai-policies-for-journals) asks; check your target journal's current instructions), a Methods sentence for each research use and a caption note for each AI-assisted explanatory figure. Grammar-only use needs no declaration under the Elsevier policy; check your journal. `manuwright disclose --check` checks the record's structure and paths; whether the disclosure is adequate is for the independent review and the human signoff. Example: `docs/ai_usage.example.json`.
- `checklist`: the reporting checklist (CONSORT, STROBE, PRISMA, CARE) with item locations.

In the demo these took most of the effort:

- **Bindings.** 155 numbers were bound. Most matched exactly one CSV cell; the rest (for example several `120`s, `60`s and `p < 0.001`s) were assigned by reading each sentence. Since v1.10.0 `manuwright bind` does the bookkeeping: it binds every number found in exactly one single-number cell, lists the numbers found in several cells (with a best guess) and the numbers found in none, and writes `review/result_bindings.json` with `--write`. What a CSV cannot say (time point, population, comparison, unit) comes from `review/bindings_overrides.json`, once per results file; without it those numbers stay unresolved, never filled in. A number in several cells is settled by a `numbers` entry keyed by file, line, number and occurrence, with a few words of the line (`line_text`) so it never follows an edited sentence:

```json
{"tables": {"results/table2_outcomes.csv": {"timepoint": "during surgery", "population": "all patients",
                                           "comparison": "MIS-TLIF vs open TLIF", "unit": {"p": "none", "*": "mL"}}},
 "numbers": [{"artifact": "drafts/05_results.md", "line": 5, "number": "60", "occurrence": 1,
              "line_text": "Each group had 60", "cell": "results/table2_outcomes.csv:2:MIS_n"}]}
```

  Audit the automatic matches too: a unique value can still carry the wrong label, and the semantic data review checks the meaning. Add summary rows (for example an "All" row with n = 120) to the results instead of binding a total to an unrelated cell. Bindings of a section that has not changed since are kept.
- **Checklist.** Download the current official checklist (CONSORT 2025 from the CONSORT-SPIRIT website in the demo), map every item to a location or a reason, and let the independent reviewer check it. The reviewer rejected item 26 twice until group summaries, a risk difference and a risk ratio with CIs were reported. Each new analysis needed an approved analysis-plan amendment and was labelled post hoc.
- **Review rounds.** Seven rounds in total; the last two were clean. Beyond the two automatic rounds of Rule 9, continue only with the author's decision.

![Round 6 review: all six dimensions PASS](images/manual/32_codex_semantic_review_round6_pass.png)

Any later edit makes the review and the signoff stale, as intended. In the demo, fixing reference punctuation after signoff did exactly that; the review and signoff were redone.

![Reviews go stale after a change](images/manual/22_stale_after_edit.png)

Then `manuwright build --project project.json` writes the DOCX package (manuscript, title page, one file per table, `verification.json`, output hashes). It re-checks everything first and refuses stale inputs. Open the files and check them by eye before submitting.

![Submission PASS and build](images/manual/23_submission_pass_build.png)

## 11. Revision: letter-blind re-review

The steps after reviewer comments arrive. Rules in detail: [revision_guide.md](revision_guide.md).

1. Save the comments as `review/reviewer_comments_REV1.md` in this form; the numbers let the tools count every comment.

```text
Reviewer #1:
Comment 1) Please report the follow-up rate.
Comment 2) Define leg pain.
```

2. Save only the changed sections in `drafts/revision/REV1/` with `_REV1` (for example `04_methods_REV1.md`); the response letter is `response_letter_REV1.md` in the same folder. Every response that claims a manuscript change carries a `[CHANGE]` block.

```text
Comment 2) Define leg pain.

[CHANGE]
comment_id: R1-C2
claim: defined the leg pain scale anchors
section: 04_methods
expected_terms: worst pain
[/CHANGE]

Response: We thank the reviewer and defined the scale.

Revised text:
"Leg pain was measured with a 0-10 numeric rating scale (0, no pain; 10, worst pain)."
```

3. **Letter-blind re-review.** A reviewer who reads the response letter first is pulled toward the authors' account, so the verdict is recorded before the letter is seen.

```sh
manuwright blind-review packet --comments review/reviewer_comments_REV1.md \
  --revised drafts/revision/REV1 --out review/blind_REV1
```

The packet holds the comments, the original and revised sections and their diffs, and no response letter. Sections the revision left unchanged are in `original/` too, so an answer such as "already reported in the Results; no change" is confirmed with `final_anchor: original/05_results.md: "quoted text"`. The reviewer (another model or a person) fills `review/blind_REV1/verdicts.md` phase by phase.

| Phase | Sees | Records |
|---|---|---|
| Phase 1 | The comments only | What the manuscript must show if the comment is fully addressed (`expectation`) |
| Phase 2A | Original, revised, diffs (no letter) | A verdict (FULLY, PARTIALLY, NOT_ADDRESSED, MADE_WORSE, CANNOT_VERIFY) and where in the manuscript (`anchor`) |
| Phase 2B | Now the letter too | The final verdict; a changed verdict needs a basis (`author_pointer`, `valid_rebuttal`, `scope_correction`) and a raised one the place in the revised text (`final_anchor`) |

```sh
manuwright blind-review check review/blind_REV1/verdicts.md
```

PASS needs every comment at FULLY or PARTIALLY and no empty field. A change that exists only in the letter, not in the manuscript, does not pass. Record `response_alignment` in the phase 8 gate after this PASS.

![Letter-blind re-review: a verdict raised only by the letter fails](images/manual/64_blind_review.png)

4. **Response and revision checks.**

```sh
manuwright response-coverage drafts/revision/REV1/response_letter_REV1.md --comments review/reviewer_comments_REV1.md
manuwright revision-claims drafts/revision/REV1/response_letter_REV1.md
manuwright verify --project project.json --profile revision
```

`response-coverage` checks that every comment has a response; `revision-claims` checks that each change claimed in a `[CHANGE]` block is really in the revised section. Both returned `PASS` in testing.

5. **Tracked-changes manuscript (v1.10.0).** Most journals ask for a marked copy. Set `"tracked_baseline"` in `project.json` to the merged `manuscript_*.md` of the build you submitted (in its `output/<run>/` folder); `manuwright build` then writes `manuscript_REVn_..._tracked.docx` beside the clean manuscript. Paragraphs are compared in order: a changed paragraph shows as the old one deleted and the new one inserted, so Accept all changes gives the revision and Reject all the submitted text. Tables are separate files and are not tracked (a manuscript with a table in the main text is refused). Any two Markdown files: `manuwright track-changes OLD.md NEW.md -o tracked.docx`. Open it in Word before sending.

![Response checks](images/manual/65_revision_checks.png)

## 12. Updates

```sh
manuwright update --check
manuwright update                         # installs, then runs `manuwright agents update` (--no-agents to skip)
manuwright config set auto-update on      # patch releases only, at most daily
manuwright init --refresh-rules --all     # every registered paper: update its agent rules (update now does this itself)
manuwright check                          # one report of what is current, with the fix for each ✗
```

`check` also shows the writing mode and whether a learned style exists. Agent rules (`AGENTS.md`/`CLAUDE.md`) update themselves (v1.9.5): `manuwright update` refreshes every registered paper, and opening a paper folder in Claude Code or Codex refreshes that paper at session start (Windows included). Only unedited copies ManuWright wrote are replaced (.bak kept). A file you wrote or edited, a deleted file and a paper that pins another engine version are left alone until you run `manuwright init --refresh-rules` in that folder (v1.9.6). In a folder without `project.json` (an older paper that copied the template) it changes nothing; move such a folder as in `docs/migration_guide.md`. Several papers in one folder: instead of `project.json`, one `project.<paper>.json` per paper, with each paper's files in `drafts/<paper>/`, `data/<paper>/`, `results/<paper>/` and `review/<paper>/`. Inside a paper's subfolder commands find its manifest without `--project`.

Auto-update waits when a registered paper pins the engine (`"engine": ">=1.8,<1.9"` in `project.json`) or holds a fresh review that an engine change would invalidate. Roll back with `manuwright update --to <version>`.

On Windows with a uv install, `manuwright update` cannot install in place (Windows cannot replace the running `manuwright.exe`). From v1.9.7 it opens a PowerShell window instead: the window waits until ManuWright has closed (close Claude Code or Codex sessions if it says it is still waiting), installs the new version, refreshes the agent adapters and the papers' agent rules, and waits for Enter. If no window can open, it prints the same steps as one line to paste into a new PowerShell window: `uv tool install --force git+https://github.com/grotyx/Academic_writing_c_claudecode@vX.Y.Z; if ($?) { manuwright agents update; manuwright init --refresh-rules --all --auto }`. Updating from v1.9.6 or earlier still prints this line once, because the old version runs the update. Even if you only run the install part, each paper updates its rules the next time you open it. If an earlier update left `ModuleNotFoundError: No module named 'manuwright'`, the same command repairs it.

Check that an update worked:

```sh
manuwright --version                 # CLI version and engine folder
manuwright update --check            # "(up to date)" when the newest release is installed
claude plugin marketplace list       # manuwright path = the engine folder printed by --version
codex plugin marketplace list        # same path
```

The engine folder can change on reinstall (for example `.../python3.11/site-packages/manuwright` → `.../python3.12/...`). `manuwright agents update` re-adds the Claude and Codex marketplaces from the current folder, so they never point at a deleted path. An agent that still reports a different plugin version after `agents update` needs a restart.

### Settings

`manuwright setup` walks through everything below in one pass. It proposes the main model and the reviewers (v1.9.10) and asks before saving them, since the reviewers read the whole draft (v1.9.12): Claude writes; Codex and Antigravity review on your subscription when they are installed (the Muse CLI too); and the newest mid-price DeepSeek, Qwen and Meta Muse models review on opencode Go when it offers them, otherwise on OpenRouter (about $0.08 a review for the three; setup then asks for the OpenRouter key). A later run keeps reviewers you changed unless you accept the new set, and an empty reviewer list (review turned off) stays off unless you type y. To choose yourself, run `manuwright setup --custom`, where models are chosen from menus, not typed: the main model is picked from a list (or "other"), and the agent reviewers (Claude Code, Codex, Muse, Antigravity/Gemini: run on your subscription, no API cost), OpenRouter models (pay per use) and opencode models (opencode Go subscription) are checklists — ↑/↓ to move, Space to tick, Enter to finish, Esc to keep the current choice, and a number key fills the checklist with a recommended set (OpenRouter: 1 balanced, 2 budget, 3 strong; opencode: 1 Go, 2 Go budget). The lists hold the newest GLM, Kimi, MiniMax, DeepSeek, Qwen, Xiaomi MiMo and Meituan LongCat models, checked against the live lists with an estimated cost per review (about $0.002–0.05 for most). Without an interactive terminal (or on Windows) the same sets are offered by number. The main-model list marks which agent CLI runs each model ("Claude Code installed", "Codex not installed") and lists models you can run first; type a number, or a model id for one not listed. An agent name such as `claude` is not a model and is refused with a hint. Agent reviewers are looked up on this computer (v1.9.9): setup says which agent CLIs it found and offers only those, then asks which model each one runs, from what that CLI reports: Claude Code's aliases (opus, sonnet, haiku), the models `agy models` lists, your Codex default from `~/.codex/config.toml` (Codex has no list command), the CLI's own default, or a typed id. The choice is saved as `review.<agent>-model`; `manuwright models` shows the same list. When OpenRouter models are chosen, setup asks for your OpenRouter API key (typed as `****`, then shown as `sk-or-v1...abcd`, checked with OpenRouter, saved owner-only in `~/.manuwright/secrets.json`; Ctrl+V pastes it, and where a terminal does not deliver the paste (Windows Terminal running PowerShell) copy the key and press Enter on the empty prompt to read it from the clipboard; an `OPENROUTER_API_KEY` environment variable takes precedence). `manuwright models` prints the same sets any time. Free and "contributor" tiers are left out because they may keep prompts, and a review sends the unpublished manuscript. It (Enter keeps a value, `-` clears it), then offers your journal list once if you have none (Enter detects your field from your papers' references, a preset or JCR categories set it, `-` skips; section 9c), then the Obsidian library. Use `manuwright config set <key> <value>` for a single change.

![manuwright setup](images/manual/50_setup.png)

| Key | Meaning |
|---|---|
| `main-model` | Model that writes the manuscript; reviewers using it are flagged |
| `review.reviewers` | Default reviewers, e.g. `codex,opencode,muse,agy,openrouter` |
| `review.openrouter-models` | Models used for a bare `openrouter` reviewer |
| `review.<agent>-model` | Model for `claude`, `codex`, `opencode`, `muse` or `agy` |
| `auto-update` | `on`/`off`: automatic patch updates |
| `docx.font`, `docx.size`, `docx.line-spacing`, `docx.margin-inches`, `docx.heading-size`, `docx.subheading-size` | Your default Word style (default Times New Roman 10 pt, double spacing, 1-inch margins) |
| `docx.line-numbers`, `docx.page-numbers` | `continuous`/`page`/`off` and `center`/`right`/`off` |

`manuwright config` prints the settings; `manuwright config unset <key>` removes one.

### Per-paper settings: target journal and Word style

The reference format and the Word layout belong to each paper, not to your global settings. Inside a paper folder run:

```sh
manuwright target
```

It asks two things from menus and saves them in that paper's `project.json`: the target journal (one of the presets below, or none) and the Word style (keep, default, or this paper's own font, size, line spacing, margins, line numbers, page numbers). Other papers are not affected. Changing it after a review makes that review stale, as any `project.json` edit does. `setup` no longer asks about Word style; the `docx.*` config keys above remain only as an optional personal default.

### Personal library: Word styles, team profile, writing style

Things you reuse across papers live in one place, `~/.manuwright/library/`, whichever folder you run the command from; `manuwright library` shows what is there. Files you add are copied in, so the originals can move. A name that already exists is never overwritten unless you add `--replace`. Each paper keeps its own copy (a Word template goes to `templates/` in the paper), so changing the library later does not change existing papers.

```sh
manuwright library docx add bjj_template.docx --name bjj --journal bjj   # a Word file for one journal
manuwright library docx add lab_template.docx --name lab --team          # or a team / --personal style
manuwright library docx save bjj                                         # or: the current paper's style
manuwright library profile --edit                           # team: authors, affiliations, ORCID, funding
manuwright library profile --import profile/authors.md      # or reuse an existing one
manuwright library writing add my_2024_paper.pdf --kind own   # papers that show your writing style
manuwright library writing import Style/                      # or an existing Style/ folder
```

- **Word styles.** Word layout usually follows the target journal, so a style can be saved for a journal (`--journal`), for the team (`--team`) or as your own (`--personal`); `docx save` inside a paper links it to that paper's journal. In `manuwright target`, after you pick the journal, a style saved for that journal is listed first and preselected; team and personal styles follow. A Word template keeps its own fonts, heading styles and margins; the build drops the template's text and uses its styles. Only what you set on top (for example line numbers) is changed.
- **Team profile.** Every new paper gets a copy in `profile/authors.md`, which the title page is written from. You can also ask your agent: "Fill my ManuWright team profile from this CV". It edits the library file, never guesses an ORCID or grant number, and leaves `[...]` for what it does not know.
- **Writing style.** In `manuwright library writing import Style/`, `writing` is the command and `Style/` is the folder you import from (here the Style folder of a template checkout). Turning your papers into a style needs an LLM. After `writing add`, ask your agent "register my writing style in the ManuWright library". The ManuWright skill follows `Style/style_guide.md`: patterns and measured numbers (sentence length, citation density), no copied paragraphs. It writes the anchors, `terminology.md` and `style_spec.md`. New papers get them in `Style/` and use them for `/style-pass` and the terminology lint. Source PDFs stay in the library.

### Keeping what a paper teaches (memory)

Wording decisions, author details and what you learn about journals and reviewers collect in your personal library and carry into the next paper. One rule: **add, never overwrite or delete.** A changed file keeps a `.bak`, and a disagreement is reported, not resolved for you.

| In chat | Command | Where it goes |
|---|---|---|
| "from now on use used, not utilized" | `manuwright library term --prefer used --avoid utilized` | The library's and this paper's registry (`Style/terminology.md`); the checks enforce it |
| "remember: Spine wants a capital P" | `manuwright library note "Spine uses a capital P" --topic journal` | The library's `notes.md`, shown to the agent at every session start in a paper folder |
| "add Dr Kim (MD, ORCID ...) as a co-author", "her affiliation changed" | (no command: the agent edits) | Only that person's lines in the library team profile and this paper's `profile/authors.md`; the changed lines are shown first |
| "sync my library" | `manuwright library sync --pull` | Adds the library's rules, style anchors, style spec and team profile that this paper lacks |
| "send this paper's rules to my library" | `manuwright library sync --push` | The other direction |
| "show the difference" | `manuwright library sync` | Reports only |

What happens on its own:
- Rules you approve from your edits (`style edits --apply`) go to the paper and the library.
- Opening a session in a paper folder adds the library's new rules and anchors to that paper, and the agent says in one line what came in. `manuwright config set library-sync off` (or `ask`) turns that off or makes it ask.
- The same avoided word with a different preferred word, or a style spec or team profile that differs, is shown as `CONFLICT` / `differs`; the author decides.

A clone of the engine template is never synced (its Style/ is the public template). The `Library sync` row of `manuwright check` shows the rule and note counts and whether a team profile exists.

### Journal reference style

The target journal chosen in `manuwright target` (or `"journal"` in `project.json`) makes the build write its reference format and in-text markers (superscript where the journal uses them):

```sh
manuwright format-references drafts/*.md --journal nejm --fetch   # cache full PubMed metadata once, preview the list
```

```json
"journal": "nejm"
```

![Journal reference formats](images/manual/51_journal_references.png)

With `--fetch`, JBJS (every author listed) gets all 11 authors of Nakarai 2022, where the registered citation stopped at six. NEJM cuts to three, drops the issue and abbreviates pages; adjacent tags become one superscript marker.

Presets: `vancouver`, `ama` (JAMA), `nejm`, `lancet`, `spine`, `spine-j`, `bjj`, `jbjs`, `neurospine`, `jns-spine`, `gsj`, `corr`, `asj`, `esj`. The rules of each are listed in [harness_guide.md](harness_guide.md). Check the journal's current instructions before submitting.

## 13. Troubleshooting

| Symptom | Cause and fix |
|---|---|
| A section was written without an approved plan | Hooks only exist in Claude Code and Codex. Template: upgrade to v1.8.5+ (relative hook paths failed after a `cd`). Codex: trust the plugin hooks. Others: run `manuwright verify`. |
| `init` says "system folder" or "could not create the paper folder" | The terminal is in a folder you cannot or should not write to (an administrator PowerShell starts in `C:\Windows\System32`). `cd ~/Documents` (Windows: `cd ~\Documents`), then `manuwright init my-paper`, or give a full path. |
| `Hooks need review` in Codex | New or changed plugin hooks. Review, then trust the ManuWright hooks. |
| Lint flags a term your plan chose | Give the paper its own `Style/terminology.md` and set `terminology` in `project.json`. |
| `one or more declared artifacts are missing: ...` | `project.json` lists sections that do not exist yet. Edit `artifacts`. |
| Numbers in Discussion fail | Literature values: add a `numeric_exemptions` reason and have the semantic review check them. A single non-result number ("12 months"): a `numeric_allow` entry (section 8). |
| Review became stale | Something in its dependencies changed. Rebuild the packet and review again. |
| Plugin/CLI version warning | Run `manuwright agents update`, then restart the agent. |
| `Obsidian MCP is unavailable` | Open the vault in Obsidian and turn on Settings > RefWright > External AI (MCP); restart the agent's MCP connection. |
| New vault does not load the plugin | Obsidian's restricted mode: allow community plugins for that vault. |
| agy returns nothing for MCP or review | Headless mode cannot grant tool permission; use agy interactively, or rely on the text-only review prompt (built in). |
| A reviewer is `not_independent` | It uses the same model as `main-model`; pick another model for that reviewer. |
| `BLOCKED by workflow gate (CLAUDE.md Rule 8): ...draft_plan.md: ...` | The end of the message names the reason: a placeholder left on a given line, approval not ticked, empty items, or the plan was edited after approval (show the change and approve again). |
| No section card or prose findings | Outside a paper folder, or the mode is `off`. Run `manuwright mode` in the paper folder. |
| `BLOCKED by academic writing mode (strict)` | A *MUST FIX* sentence in strict mode. Rewrite it, or say "academic mode on" to return to academic. |
| The mode does not change | The environment variable `MANUWRIGHT_WRITING_MODE` wins; remove it and the saved setting applies. |
| A learned style does not affect the checks | Fewer than 3 papers, or no section headings found. See `manuwright style status` and the skipped lines of learn. |
| `search audit` cannot reach PubMed | Check the internet connection and run the same command again. |
| `... is or passes through a link; use the file itself` (or `'..' after a link ...`) | Since v1.11.3 a file that the checks read or write inside the paper must be the real file, not a symbolic link (or Windows junction) to somewhere else. Copy or move the file into the paper and point `project.json` at it. Folders the checks do not read (for example `knowledge/pdf/`) may stay links. |
| `blind-review packet` finds no comments | Save the comments as `Reviewer #1:` followed by `Comment 1) ...`. |
