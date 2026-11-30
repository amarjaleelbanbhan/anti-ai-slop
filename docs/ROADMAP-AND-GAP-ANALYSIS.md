# Roadmap and gap analysis

Ordered by the priorities in the project direction. "Done" items were fixed in this session; the rest are open.

## 1. Critical correctness and security
| Gap | Status |
|---|---|
| Publishing the unlicensed `academic-writing-toolkit/` would redistribute it without permission | Done: excluded via `.gitignore` and `NOTICE.md` |
| Research dumps of unknown provenance (third-party content) could be published | Done: excluded |
| A labelled-as-verified claim in the plugin audit was wrong (eval attempt) | Done: corrected |
| Authorship of `academic-writing-toolkit` was described inconsistently | Done: the maintainer confirmed they wrote it (2026-11-30), and the docs were corrected |
| `academic-writing-toolkit` has no license file | **Open, maintainer decision:** add a license if it should be published |
| The secret scanner is regex-only and can miss custom formats | Open, low risk: datasets are small and human-reviewed |

## 2. Core functionality
| Gap | Why it matters | Next step |
|---|---|---|
| The skill's effect is unmeasured | It is the most immediately useful deliverable; without evals, its value is an assumption | Log in the CLI and run `claude plugin eval . --case "aas-*" --runs 3`; record with/without scores |
| No deterministic rule modules | Citation resolution and claim-vs-log checks are precise, testable, and need no training data | Build `tools/checks/citations.py` (DOI/URL resolution, report only) and `tools/checks/status_claims.py` |
| The detection engine is design only | No detector exists | Wait for Milestone 1 data |

## 3. Dataset and evaluation quality
**Milestone 1: first human-reviewed release.**

1. **Collect 150 to 300 real records**, all of them licensed or permission-documented:
   - consented community submissions through the issue template;
   - CC-licensed or public-domain texts;
   - the maintainer's own past work.
   Fill the origin × quality grid (human, hybrid, and AI, at both high and low quality).
2. **Annotate:** two independent human annotators per record, adjudication, and an agreement figure.
3. **Report class balance** per split. If any class has fewer than 20 records in validation, keep collecting
   rather than resampling.
4. **Run the notebook.** Train only if its gate passes.

Smaller gaps:
- 7 taxonomy tags have no example.
- Coverage is English only.
- Lexical-only near-duplicate detection misses paraphrases.

## 4. Skill effectiveness
- Add eval cases for code (an unrequested refactor, a swallowed exception), UI (a dead CTA), and a high-stakes
  advice case, each with free regex graders where possible.
- Measure triggering: does the skill fire on review and status-report prompts and stay quiet on unrelated ones?
- Add a drift check between skill references and knowledge-base corrections.

## 5. Developer and contributor experience
- The first outside contributor should test `CONTRIBUTING.md`, and gaps should be fixed from their feedback.
- Add `good first issue` items: missing tag examples, and source verifications (S01, S04, S05, S06).

## 6. Optional future work
- Map the S08 code-issue taxonomy into `COD-` patterns after reading it in full.
- Separate data tracks and schemas for code, UI, and media, only once licensed assets and annotators exist.
- Non-English tracks, only with native-speaker annotators.

## Deliberately not planned
- AI-authorship detection as a product feature.
- Bulk synthetic data generation to inflate counts.
- One model across all modalities.
