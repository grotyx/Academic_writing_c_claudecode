# Review Lenses (v0.3.1)

A manuscript fails in four different ways: it does not matter clinically, it cannot be reproduced, its statistics do not support its claims, or it reads badly. Each lens below is one of those checks, with what to look at and the questions to answer. Apply the lens that fits the section you are writing or reviewing; a lens is a checklist, not a character to play.

| Lens | Sections | Catches |
|------|----------|---------|
| Clinical | Introduction, Discussion, Conclusion | Findings that do not matter to patient care, or claims beyond it |
| Methods | Methods, Results, Tables, Figures | Work another group could not reproduce; unhandled bias |
| Statistics | Analysis plan, Methods, Results, all numbers | Wrong tests, missing estimates, numbers that disagree |
| Editorial | Whole manuscript, final pass | Broken flow, inconsistency, redundancy, journal non-compliance |

---

## Clinical lens

**Sections:** Introduction, Discussion, Conclusion

### Check
- The clinical context and rationale for the study are stated.
- The knowledge gap is a gap in practice, not only in the literature.
- Findings are interpreted for patient care, with risk and benefit.
- Clinical significance is separated from statistical significance.
- Implications match what the design can show (see the claim-strength rules in `WORKFLOW.md` and the writing mode).
- Implementation barriers and the "so what?" are addressed.

### Questions
- Would this change how patients are treated?
- Is the finding clinically meaningful, not only statistically significant?
- What would a practising clinician want to know?

---

## Methods lens

**Sections:** Methods, Results, Tables, Figures

### Check
- The design fits the research question and is justified.
- Inclusion and exclusion criteria are explicit.
- Data collection and outcome measures are standardised and defined.
- Sources of bias are named, with how each was reduced.
- Missing data are reported and their handling stated.
- Follow-up is described.
- Another group could repeat the study from the Methods alone.
- Tables and figures are clear and match `results/*.csv`.

### Questions
- Could another researcher reproduce this exactly?
- Is the method appropriate for the question?
- Is there a flaw that could invalidate the results?

---

## Statistics lens

**Scope:** analysis plan and every statistical statement. Detail: `docs/statistical_analysis_guide.md`.

### Check
- Each test suits the data type and distribution, and the choice is justified.
- Sample size is adequate for the conclusions drawn.
- The analysis hierarchy (primary, secondary, exploratory) is defined before analysis.
- Only the analyses the question needs are run (parsimony).
- Multiple comparisons are corrected or the lack of correction is stated.
- Effect sizes and 95% CIs are reported, not only *p* values.
- Clinical significance is judged against the MCID or NNT where one exists.
- Subgroup analyses have an interaction test.
- Missing-data handling and sensitivity analyses are planned.

### Common errors
- [ ] Test inappropriate for the data type
- [ ] Missing multiple-comparison correction
- [ ] Sample size too small for the conclusion
- [ ] *p* value misinterpreted
- [ ] Effect size or confidence interval missing
- [ ] Numbers inconsistent between sections
- [ ] *p* values in an RCT Table 1
- [ ] No primary/secondary distinction
- [ ] A non-significant result written as "no difference"
- [ ] Subgroup analysis without an interaction test

### Questions
- Are the statistics appropriate for the data?
- Do the analyses support the conclusions?
- Is there enough power to detect a meaningful difference?

---

## Editorial lens

**Scope:** whole manuscript; final pass and QC rounds.

### Check
- [ ] Numbers match: Abstract ↔ Methods ↔ Results ↔ Tables
- [ ] Terminology consistent (`Style/terminology.md`)
- [ ] Abbreviations defined on first use
- [ ] No redundancy between sections (Rule 2)
- [ ] Citations placed after the specific claims they support
- [ ] Reference format matches the journal
- [ ] Figures and tables cited in order
- [ ] Tense and voice fit each section
- [ ] The argument flows from paragraph to paragraph and section to section

Sentence length, voice and hedging targets are measured per section: use `manuwright style card <section>` and `docs/writing_guide.md`, not a fixed rule here.

### Questions
- Is it clear to readers outside the specialty?
- Will reviewers find errors or inconsistencies?
- Does every sentence add something?

---

## Which lens, when

| Task | Lead | Also apply |
|------|------|------------|
| Study design, analysis plan | Methods | Statistics, Clinical |
| Introduction | Clinical | Editorial |
| Methods | Methods | Statistics |
| Results, Tables, Figures | Methods | Statistics, Editorial |
| Discussion, Conclusion | Clinical | Statistics, Editorial |
| Statistical review (QC Round 5) | Statistics | Methods |
| Logic, terminology, final polish (QC Rounds 3-4, Phase 5) | Editorial | all |
| Response letter (Phase 8) | Editorial | the lens of each comment |

A lens applied by the model that wrote the text is self-review. Independent review follows Rule 9 and Rule 11 in `WORKFLOW.md`.

---

## Other study types

- **Systematic review / meta-analysis:** add a search lens (databases, search terms, deduplication, PRISMA flow) and a quality lens (RoB 2, ROBINS-I, Newcastle-Ottawa, GRADE).
- **Clinical trial:** add a trial lens (protocol, randomisation, blinding, registration, CONSORT).
- **Basic science:** the clinical lens becomes a mechanism lens (experimental design, mechanistic interpretation); add a data-analysis lens for computational work.
- **Case report:** clinical and editorial lenses; the statistics lens is usually not needed. Check consent and CARE.

To add a lens, copy one section above: name, sections, what to check, the questions it answers.
