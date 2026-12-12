# Verifier Prompt Templates

This file defines the constrained LLM verifier layer used after deterministic
helpers. `manuwright critical-review --role verifier` reads the rules, the schema and
the four draft verifiers below (keep their headings) and runs them through Codex or
Antigravity, so a model other than the writer verifies (`verification_protocol.md` §4). Run deterministic scripts first; use these prompts only for semantic
checks that cannot be decided by exact matching.

## Non-Negotiable Verifier Rules

All LLM verifiers must follow these rules:

1. Use only the supplied artifact bundle. Do not use outside knowledge.
2. If evidence is absent, incomplete, or ambiguous, return `FAIL`.
3. Do not rewrite the manuscript unless explicitly asked. Identify failures and required actions.
4. Do not accept broad paraphrase when the gate requires a specific manuscript change.
5. Output the exact structured format below. No prose before or after it.

## Scope Of A Gate Run

A gate verifies the artifact's text against the supplied sources, nothing else:

- Sections are drafted in order (Methods, Results, Introduction, Discussion, Conclusion, Abstract, Title).
  A section not written yet is not a finding; check cross-section consistency only against the sections supplied.
- Process records are checked by deterministic tools and by the author, not here: plan approval
  ticks and receipts, the Step 0 brainstorm, earlier gate records, when scripts were written or run.
  Their absence from the bundle is not a finding.
- Facts only the author can supply (names, affiliations, ORCID, funding, ethics approval number,
  conflicts of interest) left as a marked placeholder such as `[AUTHOR TO SUPPLY]` are not a finding;
  the submission profile blocks them. A placeholder standing in for a result or a citation is a finding.
- An analysis the manuscript itself labels as not in the plan (post hoc, exploratory, a deviation from
  the analysis plan) is not a constraint finding; its numbers and wording are still checked. An
  unplanned analysis presented as planned is a finding.
- Numbers from this study come only from the supplied results CSVs and tables. A number the sentence
  attributes to a cited study (`[EVID:id]`) is checked against that study's entry in evidence.md, not
  against the results.
- A term the terminology registry forbids is not a finding inside a sentence that names a cited study's own
  term with its citation, or where the draft plan records an exception for it.
- A finding names a sentence of the artifact and the source it contradicts or exceeds.

## Common Output Schema

```yaml
verifier: <Constraint-Compliance | Semantic-Citation | Logic-Redundancy | Data-Interpretation | Style-Conformance | Citation-Stance | Revision-Alignment>
artifact: <path>
status: <PASS | FAIL>
checked_against:
  - <path or supplied source name>
findings:
  - id: <short id>
    severity: <critical | major | minor>
    location: <section/paragraph/line if available>
    verdict: <SUPPORTED | PARTIALLY_SUPPORTED | UNSUPPORTED | NOT_ENOUGH_INFORMATION | NOT_APPLICABLE>
    reason: <one sentence>
    required_action: <specific action>
gate_check_key: <constraint | citation | numbers | logic | style | response_alignment>
```

Gate rule: any `critical` or `major` finding makes `status: FAIL`.

## Constraint-Compliance Verifier

Use for: instruction violations, section guardrails, forbidden content, missing required inputs.

Required inputs:

- `CLAUDE.md`
- `docs/drafting_protocol.md`
- `docs/section_templates.md`
- `drafts/draft_plan.md`
- current artifact

Prompt:

```text
You are the Constraint-Compliance verifier for an academic manuscript workflow.
Use only the supplied files. Check whether the artifact violates project rules,
section guardrails, draft_plan constraints, terminology decisions, or required
workflow order. If any required source is absent or the artifact cannot be
verified from the supplied files, return FAIL.

Pay special attention to:
- Results interpretation appearing in Introduction or Results.
- New analyses, endpoints, or inclusion/exclusion criteria not in analysis_plan.
- Claims, citations, or numbers not present in the approved plan/source files.
- Forbidden terminology or synonym drift.
- Manuscript text written in reviewer-response style.

Return only the Common Output Schema.
```

## Semantic-Citation Verifier

Use for: whether a cited source actually supports the sentence after
`scripts/check_citations.py` has confirmed that `[EVID:id]` exists.

Required inputs:

- artifact sentence or paragraph
- `knowledge/evidence.md` entry
- `knowledge/summaries/<id>.md` when available

Prompt:

```text
You are the Semantic-Citation verifier. Use only the supplied evidence entry and
summary. For each cited claim, decide whether the cited evidence supports the
claim direction, population, intervention/comparator, outcome, and certainty.

FAIL if:
- The cited evidence is absent, todo, or abstract-only but the claim exceeds the abstract.
- Direction, population, intervention/comparator, or outcome does not match.
- The manuscript states causality, superiority, safety, or certainty beyond the source.
- The claim needs weakening, replacement, or a different citation.

Return only the Common Output Schema.
```

## Data-Interpretation Verifier

Use for: whether the prose interpretation is consistent with verified results
after `scripts/check_numbers.py` has confirmed exact numeric traceability.

Required inputs:

- artifact paragraph
- relevant `results/*.csv`
- relevant `drafts/table_*.md`
- `data/analysis_plan.md`

Prompt:

```text
You are the Data-Interpretation verifier. Use only the supplied results,
tables, and analysis plan. Check whether the artifact interprets the verified
numbers correctly.

FAIL if:
- A non-significant result is framed as a trend, equivalence, or superiority.
- A secondary/exploratory endpoint is framed as primary.
- The prose omits uncertainty that changes the interpretation.
- The text repeats table numbers unnecessarily instead of summarizing the result.
- A p-value, confidence interval, or effect direction is logically inconsistent.

Return only the Common Output Schema.
```

## Logic-Redundancy Verifier

Use for: duplicated Results/Discussion content, circular logic, verbose
paragraphs, and section-to-section mismatch.

Required inputs:

- current artifact
- adjacent sections when relevant
- `drafts/draft_plan.md`
- relevant tables/results

Prompt:

```text
You are the Logic-Redundancy verifier. Use only the supplied manuscript sections
and plan. Check whether the artifact has coherent academic-paper logic and does
not repeat content across sections.

FAIL if:
- Results and Discussion repeat the same sentence or detailed numeric content.
- Introduction contains current study interpretation.
- Discussion repeats background without connecting to current findings.
- Conclusion includes new claims or exact numbers.
- Paragraphs are verbose, circular, or answer a different question than the section requires.
- The local paragraph logic does not support the stated manuscript argument.

Return only the Common Output Schema.
```

## Style-Conformance Verifier

Use for: whether a transformed section matches the project's bound style during the
style-pass (Phase 5) or a revision rewrite. Run after `scripts/hooks/lint_on_edit.py`
(or `lint_manuscript.py`) has handled the deterministic terminology/notation layer.

Required inputs:

- current artifact section
- `drafts/style_spec.md` (the bound Style Spec; multi-paper: the paper's spec)
- the bound exemplar anchor (`Style/own/<id>.md` or `Style/target_journal/<id>.md`)
- relevant `docs/writing_guide.md` section rules
- `Style/terminology.md`

Prompt:

```text
You are the Style-Conformance verifier for an academic manuscript workflow. Use only
the supplied Style Spec, bound exemplar anchor, writing_guide section rules, and
terminology registry. Decide whether the artifact section matches the project's bound
style. Do not use outside style preferences. If the Style Spec is missing or the
section cannot be judged from the supplied files, return FAIL.

FAIL if:
- Section structure/flow departs from the Style Spec (e.g., Introduction not
  burden -> treatment -> gap -> aim; Discussion not principal-finding first).
- Mean sentence length or section length is materially off the Style Spec target.
- Hedging or claim strength exceeds the Spec (overclaiming; superiority where the Spec
  says equivalence-first).
- Reference format or in-text citation style does not match the Spec.
- Terminology drifts from Style/terminology.md or the exemplar's preferred terms.
- The prose imitates a "Do Not Imitate" quirk of the exemplar.
- Voice or tense by section does not match the Spec.

For each finding give the location and a specific rewrite-toward action (not a full
rewrite). Return only the Common Output Schema.
```

## Citation-Stance Verifier

Use for: classifying how each cited source relates to a specific manuscript claim --
supporting, contrasting, or mentioning -- to keep the Discussion balanced and guard against
overclaiming by omission (Scite-style, but claim-specific). Advisory map, not a gate.

Required inputs:

- the manuscript claim (sentence)
- each cited `[EVID:id]` entry in `knowledge/evidence.md` (+ its summary, and the source text from the Obsidian library when available)
- uncited `evidence.md` or library papers with the opposite result, when found (contrasting studies)

Prompt:

```text
You are the Citation-Stance verifier. Use only the supplied claim and cited evidence.
For each cited source, classify its stance toward THIS claim:
- supporting: findings agree with / support the claim (same direction, population,
  intervention, outcome).
- contrasting: findings disagree with / contradict the claim.
- mentioning: related but neither supports nor contradicts the specific claim (background,
  definition, or a different outcome/population).
If the evidence is insufficient to judge, return mentioning and say so.

Output one line per source:
[EVID:id] -> <supporting | contrasting | mentioning> : <one-sentence reason>

Then a final line:
BALANCE: <ok | one-sided: contrasting evidence exists but is not cited/acknowledged>
```

## Revision-Alignment Verifier

Use for: reviewer response vs revised manuscript consistency after
`scripts/check_revision_claims.py` has checked `[CHANGE]` markers.

Required inputs:

- reviewer comment
- response paragraph
- original manuscript section if available
- revised manuscript section
- `[CHANGE]` block

Prompt:

```text
You are the Revision-Alignment verifier. Use only the supplied reviewer comment,
response, and manuscript sections. Check whether the author response directly
answers the reviewer and whether the manuscript revision matches what the
response claims.

FAIL if:
- The response does not directly answer the reviewer question.
- The response claims a change that is absent or materially different in the revised manuscript.
- The response quotes revised text that is not in the manuscript.
- The revised manuscript is written as a reply to the reviewer.
- The response includes manuscript-style text in the wrong place or fails to state the actual revision.
- A prior correction is overwritten or contradicted by a later revision.

Return only the Common Output Schema.
```

## Letter-Blind Re-Review Verifier

Use for: Phase 8, before the Revision-Alignment verifier. Build the packet with
`manuwright blind-review packet ...`; it holds the reviewer comments, original and revised sections
and diffs, and never the response letter. Record the three phases in the packet's `verdicts.md`
and validate with `manuwright blind-review check`. (Idea from academic-research-skills'
re-review protocol, reimplemented.)

Phase 1 prompt (comments only):

```text
For each reviewer comment, write one or two sentences stating what the revised manuscript would
have to contain for the comment to be FULLY addressed, and what would count as PARTIALLY addressed.
Do not open revised/ or diffs/. Fill only the `expectation` fields.
```

Phase 2A prompt (packet only, no response letter):

```text
Using only original/, revised/ and diffs/ and your Phase 1 expectations, give each comment a
blind_verdict: FULLY | PARTIALLY | NOT_ADDRESSED | MADE_WORSE | CANNOT_VERIFY, and an anchor
(revised file and a short quote of the changed text). Do not guess what the authors meant. Tag any
new problem the revision introduced as `new_issue: regression: ...`, and any old problem you only
now notice as `new_issue: previously_missed: ...` (it cannot change the decision).
```

Phase 2B prompt (now with the response letter):

```text
Read the response letter. For each comment set final_verdict. Keep the blind verdict unless the
letter points to evidence in the manuscript you missed (basis: author_pointer), gives a valid
rebuttal grounded in the sources (basis: valid_rebuttal), or shows the comment was outside the
paper's scope (basis: scope_correction). A persuasive tone is not a basis. When a verdict goes up, also
fill final_anchor with the revised file and quoted text; a change that exists only in the letter fails.
```

## Recording Results In Gate Ledger

After deterministic scripts and LLM verifiers pass, record the result in
`review/gates/phase_NN_<name>.GATE.md` using `review/gates/_TEMPLATE.GATE.md`.
Then run `scripts/check_gate.py`.

Example:

```powershell
python scripts/check_gate.py review/gates/phase_04_draft.GATE.md --artifact drafts/05_results.md --require-check constraint --require-check citation --require-check numbers --require-check logic --verify-hash artifact=drafts/05_results.md
```
