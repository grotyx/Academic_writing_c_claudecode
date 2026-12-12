# Citation Assist Protocol

> Four evidence operations for citation work: suggestion, a per-claim verification report,
> citation stance and an evidence comparison table. They read `knowledge/evidence.md` and, when
> it is connected, the Obsidian reference library (RefWright, MCP server `rag-obsidian`;
> `docs/harness_guide.md`, "Obsidian reference library").

## Sources

- **Ledger:** `knowledge/evidence.md` is the only source of `[EVID:id]`. `check_citations.py`
  gates every tag.
- **Library (optional):** `rag-obsidian` `search_library` (papers), `search_findings` (extracted
  findings), `get_reference_source` (the stored full text or abstract). A paper found there is
  cited only after `manuwright evidence import-obsidian <citekey>` (or manual registration per
  `docs/evidence_guide.md`) puts it in `evidence.md`.
- **New papers:** `python scripts/search_pubmed.py search "<terms>"` (or `rag-obsidian`
  `search_pubmed` + `add_reference`).

Without the library every operation still works from `evidence.md` and its summaries.

---

## Operation 1 — Citation suggestion (`/suggest-citation [claim]`)

Goal: given a draft claim that needs support, propose the best `[EVID:id]` candidate(s).

1. **Retrieve:** entries in `evidence.md` whose summary or key points match the claim, plus
   `search_library` / `search_findings` hits when the library is connected. If nothing fits,
   search PubMed for new candidates.
2. **Register before citing:** a candidate not yet in `evidence.md` is registered as
   `[EVID:author_year]` (PMID/DOI verified) first.
3. **Output:** ranked `[EVID:id]` candidates, each with a one-line reason it supports the claim
   (direction / population / intervention / outcome). The author picks; nothing is inserted
   automatically.

Use in Phase 3 (claim→citation mapping, Rule 8) and Phase 4 (drafting).

---

## Operation 2 — Claim-verification report (`/verify-claims [section]`)

Goal: a per-sentence claim map: is each cited sentence supported by its evidence?

1. **Extract claims:** `python scripts/extract_claims.py <section> --json` → each
   `[EVID:id]`-tagged sentence.
2. **Retrieve evidence:** the `evidence.md` entry for each `[EVID:id]`, and the source text via
   `get_reference_source` when the library holds the paper (an imported entry's ID is its citekey
   with characters other than letters, digits, `_`, `.` and `-` turned into `_`: `smith:2020` → `smith_2020`).
3. **Classify:** run the Semantic-Citation Verifier (`docs/verifier_prompt_templates.md`) on
   (sentence, evidence) → `SUPPORTED` / `PARTIAL` / `UNSUPPORTED`, with a one-line reason and
   required action.
4. **Report:** write `review/claim_verification.md`: a table of `location | claim | [EVID:id] |
   verdict | action`. Any `UNSUPPORTED`/`PARTIAL` is a fix item (weaken the claim, change the
   citation, or register better evidence).

Use as a Phase 6 QC round (claim-level grounding), next to `check_citations.py` (existence)
and the Phase 4 draft gates.

---

## Operation 3 — Citation stance (`/cite-stance [claim | section]`)

Goal: tag how each cited source relates to a claim (supporting / contrasting / mentioning) so
the Discussion stays balanced.

1. **Identify** the claim(s) and their `[EVID:id]` (`scripts/extract_claims.py` for a section).
2. **Retrieve and look for contrasts:** pull each source as in Operation 2; search
   `evidence.md` and the library (`search_findings` with the opposite result) for contrasting
   studies that are not cited.
3. **Classify** each source with the Citation-Stance verifier
   (`docs/verifier_prompt_templates.md`): supporting / contrasting / mentioning + reason.
4. **Output** a stance summary; flag **one-sided** if contrasting evidence exists but is not
   cited (overclaim by omission). Use when writing or checking the Discussion.

---

## Operation 4 — Evidence comparison table (`/evidence-table [topic | EVID ids]`)

Goal: a summary-of-included-studies table for the Discussion or a PRISMA supplement.

1. **Gather records** for the target papers from the `evidence.md` entries and, when available,
   their source text (design, n, intervention, outcome, effect, p, level of evidence).
2. **Format:** emit JSON records, then `python scripts/evidence_table.py <records.json> --columns
   study,design,n,intervention,outcome,result,loe` → a markdown table.
3. **Save** to `drafts/table_evidence.md` (or a supplement). Check every number against the
   source paper before it enters the manuscript.

---

## Guardrails

- If nothing supports a claim, weaken or flag the claim; never cite a paper that does not say it
  (Rule 1).
- Library summaries and findings are machine-extracted leads; verify them against the paper.
