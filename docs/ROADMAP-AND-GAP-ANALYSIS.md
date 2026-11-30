# Roadmap and gap analysis

Ordered by the priorities in the project direction. "Done" items were fixed in this session; the rest are open.

## 1. Critical correctness and security
| Gap | Status |
|---|---|
| Research dumps of unknown provenance (third-party content) could be published | Done: excluded |
| A labelled-as-verified claim in the plugin audit was wrong (eval attempt) | Done: corrected |
| Authorship of `academic-writing-toolkit` was described inconsistently | Done: the maintainer confirmed they wrote it (2026-11-30), and the docs were corrected |
| `academic-writing-toolkit` had no license file | Done: the author added Apache-2.0 (2026-11-30), and it is published with only that and a README path fix |
| The secret scanner is regex-only and can miss custom formats | Open, low risk: datasets are small and human-reviewed |

## 2. Core functionality
| Gap | Why it matters | Next step |
|---|---|---|
| The skill's effect is unmeasured | It is the most immediately useful deliverable; without evals, its value is an assumption | Blocked on the maintainer's CLI login; the command and the judging rules are in `docs/EVALUATION-REPORT.md` |
| No deterministic rule modules | Citation resolution and claim-vs-log checks are precise, testable, and need no training data | Build `tools/checks/citations.py` (DOI/URL resolution, report only) and `tools/checks/status_claims.py` |
| The detection engine is design only | No detector exists | Wait for Milestone 1 data |

## 3. Dataset and evaluation quality
**Milestone 1: first human-reviewed release.** Tooling is ready (`docs/ANNOTATION-WORKFLOW.md`); the open work is
finding content and annotators.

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

## Phase 2 (deferred)
- **Community Lab** (submit, label, dataset explorer, consensus engine): designed in
  `docs/COMMUNITY-LAB-ARCHITECTURE.md`; not to be built until the core milestones above are complete and released.

## Deliberately not planned
- AI-authorship detection as a product feature.
- Bulk synthetic data generation to inflate counts.
- One model across all modalities.
