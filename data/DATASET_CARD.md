# Dataset card: `aislop-text` 0.1.0 (pilot)

## Summary
- **Status:** pilot. **Not suitable for training or benchmarking.**
- **Size:** 42 English text records.
- **Provenance and labels:** every record is a synthetic teaching example drafted by an LLM (Claude) for this
  project on 2026-11-30. Every label is an LLM suggestion that **no human has reviewed**
  (`annotation.label_source = llm_suggested_unreviewed`).
- **What it is for:**
  - exercising the schema and validation tools;
  - showing annotators what a complete record looks like;
  - providing contrasting pairs (a failing and a passing version of the same task) as teaching material.
- The training notebook's data gate refuses this data on purpose.

## Intended uses
- Testing dataset tooling and pipelines.
- Teaching and annotator calibration (with the caveat that the labels are unreviewed).
- Seeding discussion of label definitions.

## Prohibited and unsupported uses
- Training or evaluating a classifier and reporting its scores as evidence of anything.
- Any use as an AI-authorship detector. Origin is constant here (`verified_ai`), so the data cannot teach origin, and must not be used to.
- Judging real people or their work, including academic-misconduct decisions.
- Claims about prevalence, community opinion, or real-world quality.

## Scope
- **Modality:** text only.
- **Language:** English only.
- **Domains:** `general_writing`, `technical_documentation`, `educational_content`, `research_summary`,
  `marketing_copy`, `assistant_response`, `workplace_deliverable`.
- **Not covered:** code, UI/UX, images, video and audio. Code is in scope only as a future separate track, and two
  records are labelled `out_of_scope` (a code snippet and a surreal poem) to teach that boundary.

## Distribution (from `data/reports/dataset_report.md`)

| Label | Count |
|---|---|
| slop | 18 |
| not_slop | 18 |
| borderline | 3 |
| insufficient_context | 1 |
| out_of_scope | 2 |

- **Domains:** `assistant_response` 10, `general_writing` 8, `technical_documentation` 6, `workplace_deliverable` 6,
  `educational_content` 4, `research_summary` 4, `marketing_copy` 4.
- **Splits** (group-aware, seed 20261130): train 26, validation 8, test 8. Several classes have 0 to 2 records per split.

### Coverage by origin and quality
The project distinguishes high- and low-quality work from human, AI-assisted, and unknown origins. The pilot fills
only the `verified_ai` row.

| Origin \ quality | not_slop (high) | slop/borderline (low) | insufficient_context/out_of_scope |
|---|---|---|---|
| verified_human | 0 | 0 | 0 |
| verified_ai | 18 | 21 | 3 |
| hybrid (AI-assisted) | 0 | 0 | 0 |
| unknown | 0 | 0 | 0 |

## Sources and collection
- **Records:** all written by an LLM for this project (`source.type = llm_generated_example`). Products, people,
  studies, and citations in them are fictional, and the fabricated citation in record 7 is fabricated on purpose
  and labelled as such.
- **Excluded upstream candidates:**
  - `Dorman11/slop-classification-bucket`: its card names no upstream sources, so redistribution rights for its
    text cannot be established (source S15).
  - The local research compilations: unknown provenance.
- No scraped, social-media, or user-submitted content is included.

## License and permissions
- Records are project-owned (`source.license = project_owned`) and released under CC BY 4.0 (`LICENSE-DATA.md`).
- They contain no third-party text.
- Validation fails on any record without license and permission metadata, and on pointer-only sources that carry content.

## Labels and annotation
- **Label definitions:** `data/ANNOTATION_GUIDE.md` and `TAXONOMY.md`.
- **Per-record fields:**
  - overall label and severity;
  - nine dimension scores (null = not applicable);
  - multi-label issue tags from a controlled list;
  - rationale (standard, failure, consequence, evidence);
  - evidence quotes (validated as exact substrings);
  - span offsets (validated against `content`);
  - a suggested fix for slop and borderline records.
- **Annotation status:**
  - `annotator_count = 0` humans;
  - `adjudication_status = provisional`;
  - `individual_labels = []`;
  - inter-annotator agreement: **none measured**.
- Fields for independent human labels and disagreement exist (schema 0.2.0) but are unused in this pilot.

## Known biases and limitations
- **Measured surface shortcut (independent audit, `docs/INDEPENDENT-TECHNICAL-AUDIT.md` §D1; re-checked):**
  - slop records average 41.6 words against 59.2 for not_slop;
  - 6 of 18 slop records contain a digit against 12 of 18;
  - words such as "seamless" and "unlock" appear only in slop records.

  A model trained here would learn style, not quality. **Use these records only as test fixtures and guide examples.**
- **Circularity:** the same model wrote the text and suggested the labels. Any classifier trained on this would
  learn that model's idea of slop.
- **Easy contrasts:**
  - Slop and not-slop versions differ sharply in surface style (generic filler vs specifics).
  - A text model could separate them by vocabulary alone.
  - Real slop is often subtler.
- **Constant origin:** every record is AI-written, so false-positive rates on human writing cannot be measured.
- **Narrow language coverage:** English only, with one non-native-English example. Other languages and dialects
  are unsupported.
- **Too small** for any statistic. Per-domain and per-class cells have fewer than 5 records.
- **Taxonomy gaps:** 7 taxonomy tags have no example (see `data/reports/dataset_report.md`).

## Privacy and safety
- No personal data is intended.
- The validator scans every record for secret and PII patterns. It found 0 matches on this release
  (`data/reports/validation_report.json`).
- One example (record 15) shows harmful financial advice as a labelled negative case.

## Splits and leakage control
- **Grouping:** records that share a topic or template share a `leakage_group`, and near-duplicates share a
  `near_duplicate_group`. Groups are never split.
- **Reproducibility:** splits come from `tools/dataset/build_splits.py` with a fixed seed. `data/splits/MANIFEST.json`
  stores SHA-256 hashes, and `--verify` detects changes.
- **Locked test set:** the test split is locked. Do not tune on it.
- **Limitation:** creator-level grouping is impossible here (a single creator), and lexical near-duplicate checks
  miss paraphrases.

## Versioning, correction, and removal
- **Versions:** each record has `dataset.dataset_version` (0.1.0). The schema is versioned separately
  (`schema_version` 0.2.0).
- **Corrections and removals:** see `CONTRIBUTING.md`. They are logged in `CHANGELOG.md`.
- **Takedown:** `SECURITY.md` (private reporting).

## How to interpret any future model output
A model trained on a future, human-reviewed release gives a quality-risk estimate relative to a declared task.
That estimate is not proof of AI authorship, not a misconduct finding, and not a security, legal, or medical
certification. It must abstain when context is missing.

## What is needed before this becomes a training set
See `docs/ROADMAP-AND-GAP-ANALYSIS.md`, Milestone 1. In short:

1. Real, licensed records from human and AI-assisted sources.
2. At least two independent human annotators per gold record, with measured agreement.
3. Coverage of every target class in every split.
4. Passing the notebook gate.
