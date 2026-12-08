# Critical Appraisal Checklist for Quantitative Studies (CASP-based)

A detailed, item-level critical appraisal toolkit for postgraduate students. It places 139 checks, from the authors and the abstract word count down to the statistics, under the three CASP questions:

1. **Are the results valid?**
2. **What are the results?**
3. **Will the results help locally?**

Every CASP answer (Yes / No / Can't tell) is backed by evidence from the detailed items, so each judgement can be defended.

## Use it

| What | Where | Best for |
| --- | --- | --- |
| **Interactive checklist** | [thepalatinate.github.io/critical-appraisal-checklist](https://thepalatinate.github.io/critical-appraisal-checklist/) | Appraising a paper: rate items, answer CASP questions, get a summary and export a Markdown report |
| **Markdown checklists** | [`checklists/`](checklists/) | Printing, copying into notes, or pasting into a GitHub issue to tick off |
| **Full guideline** | [`GUIDE.md`](GUIDE.md) | Learning: decision algorithms, deep dives with worked examples, how to write the appraisal |

The interactive checklist runs entirely in your browser. Answers are kept in that browser only; use **Save** to download a copy you can **Load** later or on another device.

## What's inside

### Checklists

| File | Covers | Items |
| --- | --- | --- |
| [01 Preliminary appraisal](checklists/01-preliminary-appraisal.md) | A Authors · B Journal · C Title and keywords · D Abstract · E Structure and length · J References and transparency | 65 |
| [02 CASP Section A: validity](checklists/02-casp-section-a-validity.md) | F Introduction · G Methods (design, sampling, sample size, measurement, bias, statistics, ethics) | 48 |
| [03 CASP Section B: results](checklists/03-casp-section-b-results.md) | H Results | 11 |
| [04 CASP Section C: local use](checklists/04-casp-section-c-applicability.md) | I Discussion and conclusion | 15 |
| [05 CASP answer sheet and verdict](checklists/05-casp-answer-sheet-and-verdict.md) | CASP questions for RCT, cohort and case-control, with supporting items · fatal flaws · verdict · applicability | — |

### In the guideline

- **Stage 0:** framing the question, identifying the design, choosing the CASP checklist, reporting guideline and risk-of-bias tool.
- **CASP framework map:** which items answer each CASP question.
- **Decision algorithms:** study design, sampling method, statistical test, effect measure, causal claims.
- **Deep dives:** sample size (with worked recalculations), randomisation and blinding, confounding, registration and outcome switching, attrition and missing data, multiplicity and confidence intervals.
- **Scoring, verdict and report template.**

## How to appraise a paper

1. Read the paper three times: skim, full text, then supplements, protocol and registry.
2. Identify the design yourself (Algorithm 1) and open the matching [CASP checklist](https://casp-uk.net/casp-tools-checklists/).
3. Complete the preliminary appraisal (Parts A–E, J).
4. Work through CASP Sections A, B and C, rating each item with evidence.
5. Answer each CASP question, citing the supporting items.
6. Record fatal flaws, reach a verdict and write it up.

## Scope and caveats

- Covers **quantitative** designs: RCTs, cohort, case-control, cross-sectional, diagnostic accuracy, prediction models, economic evaluations and systematic reviews. Appraise qualitative and mixed-methods studies with the CASP qualitative checklist.
- CASP question labels here are **short paraphrases** keyed to the CASP 2024 checklists. Always work from the official forms at [casp-uk.net](https://casp-uk.net/casp-tools-checklists/).
- CASP recommends no scoring system. The optional item score and verdict thresholds are teaching aids, not validated cut-offs; a single fatal flaw outweighs any score.
- Length and word-count benchmarks are typical ranges. Check each journal's author instructions and the [EQUATOR Network](https://www.equator-network.org) for the latest reporting guidelines.

## Editing and rebuilding

The guideline in `GUIDE.md` is the single source. After editing an item table, regenerate the data, checklists and interactive page:

```bash
python3 scripts/build.py
```

No dependencies beyond Python 3.8+. The page template is `scripts/template.html`; the generated data is `data/checklist.json`.

## Licence

Content is shared under [CC BY-NC-SA 4.0](LICENSE.md), matching the licence of the CASP checklists it is designed to accompany. CASP is a programme of the Critical Appraisal Skills Programme (casp-uk.net); this project is independent and not endorsed by CASP.
