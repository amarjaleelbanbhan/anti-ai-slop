# Roadmap and gap analysis

Current as of 2026-12-03. The Phase 1 report of 2026-12-01 (`docs/PHASE-1-COMPLETION-REPORT.md`) is a historical
snapshot; its evidence logs are in `docs/evidence/phase-1/`. Older status documents (`PROJECT-REALITY-AUDIT.md`,
`INDEPENDENT-TECHNICAL-AUDIT.md`) are historical snapshots too.

## 1. Critical correctness and security
| Gap | Status |
|---|---|
| Research dumps of unknown provenance (third-party content) could be published | Done: excluded |
| A labelled-as-verified claim in the plugin audit was wrong (eval attempt) | Done: corrected |
| Authorship of `academic-writing-toolkit` was described inconsistently | Done: the maintainer confirmed they wrote it (2026-11-30), and the docs were corrected |
| `academic-writing-toolkit` had no license file | Done: the author added Apache-2.0 (2026-11-30), and it is published with only that and a README path fix |
| The citation checker could truncate DOIs containing parentheses and report a real reference as not found | Done (2026-12-01): fixed and tested |
| The secret scanner is regex-only and can miss custom formats | Open, low risk: datasets are small and human-reviewed |

## 2. Core functionality
| Gap | Status | Next step |
|---|---|---|
| Measured skill effect | **Measured: no improvement yet.** Official runner, 16 cases, clean baseline, one run per arm: the skill loaded in 5 of 15 cases (1 of 15 before the 0.3.2 description fix), and scores did not beat no plugin | Fix abstention and triggering, then `--runs 3` with a stronger judge (`docs/EVALUATION-REPORT.md`) |
| Citation existence checker | **Done:** `tools/checks/citations.py` (DOI, arXiv, URL; existence only; tested, including live) | A precision check on about 50 real references |
| Report-versus-log checker | **Done, narrow:** `tools/checks/evidence.py` checks structured verification records (command, exit code, evidence file, excerpt). It does not read natural language | Use it for the project's own reports; widen only if users need it |
| Detection engine | Design only (`docs/DETECTION-ENGINE.md`) | Wait for Milestone 1 data |

## 3. Dataset and evaluation quality
**Milestone 1: first human-reviewed release.** The tooling is ready (`docs/ANNOTATION-WORKFLOW.md`). The open work
is finding content and annotators; nothing in this repository can do that.

1. **Batch 1: 100–150 real records**, all licensed or permission-documented:
   - consented community submissions through the issue template;
   - CC-licensed or public-domain texts;
   - the maintainer's own past work.

   Annotate them with two independent human annotators and measure agreement. If Krippendorff's alpha is low, fix
   the guide before collecting more.
2. **Scale to about 650 annotated records.** That is what the notebook gate needs once the locked test split and
   excluded labels are counted (`docs/colab-training.md` §6). The 150–300 figure in earlier versions of this roadmap
   was below the gate. The gate itself is unchanged.
3. **Report class balance** per split. If any class has fewer than 20 records in validation, keep collecting
   rather than resampling.
4. **Run the notebook.** Train only if its gate passes.

Smaller gaps:
- 7 taxonomy tags have no example.
- Coverage is English only.
- Lexical-only near-duplicate detection misses paraphrases.

## 4. Skill effectiveness
- Run the 7 round-3 cases. They cover code, UI, research, abstention, high-stakes and trigger-negative behaviour.
- If the skill still ties the one-line control, narrow its promise. Keep the rules that changed behaviour (not
  over-editing good work), and consider cutting references that no case exercises.
- Add a drift check between skill references and knowledge-base corrections.

## 5. Developer and contributor experience
- The first outside contributor should test `CONTRIBUTING.md`, and gaps should be fixed from their feedback.
- Good first issues #1–#4 are open: verify sources S04, S05 and S06, and move CI off the deprecated Node 20 runtime.
  Issue #5, the unrequested-refactor eval case, was added as `aas-code-no-unrelated-refactor`.

## 6. Optional future work
- Map the S08 code-issue taxonomy into `COD-` patterns after reading it in full.
- Separate data tracks and schemas for code, UI, and media, only once licensed assets and annotators exist.
- Non-English tracks, only with native-speaker annotators.

## Lessons from `unslop-anything` (read 2026-12-01)
[erkamyaman/unslop-anything](https://github.com/erkamyaman/unslop-anything) (MIT) is a focused UI/UX skill with a
deterministic code scanner. The ideas worth keeping are below. No code or text was copied, and its 33-rule detector
is not planned for Phase 1.

- **Every rule has a clean and a defective fixture.** Its tests run the scanner on paired `clean/` and `slop/`
  fixtures. Any detection rule added here should follow that, as the citation and evidence checkers already do.
- **A hit is evidence, not a finding.** Its skill says to verify every scanner hit in context before reporting it.
  That matches this project's "pattern is a warning sign" rule.
- **A standing record of accepted exceptions.** Its project "chart" lists brand decisions, so they are not
  flagged again. The `aas-ui-brand-gradient` case tests the same behaviour here. Adding a chart-like file to this
  skill should wait until that case shows the skill gets it wrong.
- **Review before treatment, and re-check afterwards.** Its commands separate diagnosis, agreed treatment and a
  follow-up re-check. This skill's workflow already has inspect, verify and improve, then re-check.
- **Treat its statistics with care.** In its review study, the reference labels were made by Claude in five
  sessions, not by human annotators. Its rule-accuracy figures are measured against those labels, so they are not
  independently verified ground truth.

## Phase 2: Community Lab (written, not deployed)
- All seven stages in `docs/COMMUNITY-LAB-ARCHITECTURE.md` section 10 are written and tested in an emulated
  database (merged 2026-12-02).
- **Open:** deploy it (the maintainer's Supabase and Vercel accounts), test the pages in a real browser, and run a
  keyboard and screen-reader pass. The steps are in `community-lab/DEPLOY.md`.
- **Known gaps:** a password-reset page, per-IP limits, and tooling to take down a record from a published release.
- It is the planned second route to real data. Milestone 1 above does not wait for it, because the spreadsheet route
  works now.

## Deliberately not planned
- AI-authorship detection as a product feature.
- Bulk synthetic data generation to inflate counts.
- One model across all modalities.
