# Project reality audit (2026-11-30)

> **Historical snapshot (2026-11-30).** This self-audit describes the repository before the later fixes. It is kept
> unchanged as a record. For the current status, see `docs/PHASE-1-COMPLETION-REPORT.md`.

**Who audited:** the same agent that built most of the repository, in the same session. The audit is therefore
self-assessment checked against command output, not an independent review. Each status below is backed by a
command or file you can re-run.

## Starting state
Before this session, the folder held:

- `AI-SLOP-PROJECT-BRIEF.md`, the specification;
- `academic-writing-plugin/`, a protected plugin with 45 files;
- three research compilations: `Ai slop small data.md`, `AI-Slop-Investigation.md`, `gemini reserch.html`.

It was not a Git repository and had no code or tests. Everything else was created in this session.

## Status by component

| Component | Files | Status | Evidence |
|---|---|---|---|
| Dataset validator (schema, cross-field, rights, secrets and PII, duplicates, near duplicates, split leakage, reports) | `tools/dataset/validate_dataset.py`, `common.py` | **Implemented and tested** | 50+ targeted tests in `tests/test_dataset_tools.py`; real file: `0 critical, 0 warnings -> PASS` |
| Dedupe and near-duplicate grouping | `tools/dataset/deduplicate.py` | Implemented and tested (lexical only) | Tests; pilot found 1 group (aislop-text-000026/027, Jaccard 0.9) |
| Group-aware reproducible splits and hash manifest | `tools/dataset/build_splits.py`, `data/splits/` | Implemented and tested | Reproducibility, seed, group, leakage, and manifest tests; `--verify` passes |
| Human annotation workflow (spreadsheet sheets, merge, adjudication, agreement statistics) | `tools/dataset/annotation_sheets.py`, `agreement.py` | Implemented and tested; **never used with real annotators yet** | `tests/test_annotation_workflow.py` (12 tests; agreement statistics checked against hand-computed values) |
| Coverage report | `tools/dataset/report_dataset.py`, `data/reports/` | Implemented and tested | `data/reports/dataset_report.md` |
| Record schema 0.2.0 | `data/schema/record.schema.json` | Implemented and tested | Built-in checker plus an optional `jsonschema` cross-check (passes when installed) |
| Tag taxonomy and generated `TAXONOMY.md` | `data/schema/taxonomy.json` | Implemented; drift-tested | `render_taxonomy.py --check` |
| Pilot dataset | `data/processed/aislop-text-v0.1.jsonl` | **Partial by design:** 42 synthetic records with unreviewed LLM labels | `dataset_report.md`: 0 human-reviewed, 0 non-synthetic |
| Knowledge base | `knowledge-base/patterns.json`, `PATTERNS.md` | Implemented and validated; content not peer-reviewed | `tools/kb/kb.py validate`: 50 patterns and 15 categories, 0 errors (after the 2026-11-30 scope expansion) |
| Source register | `sources/source-register.csv` | Implemented; verification is partial per row | Each row records how it was verified |
| Agent Skill | `skills/anti-ai-slop/` | **Format verified; behaviour unmeasured** | `validate_skill.py` PASS; `claude plugin validate .` passed; evals not run (CLI not logged in) |
| Skill eval suite | `evals/aas-*` | Written; loads (one case loaded and ran to the auth failure) | No scored run |
| Plugin manifest | `.claude-plugin/plugin.json` | Validated | `claude plugin validate .` |
| Colab notebook | `notebooks/…ipynb`, `tools/model/build_notebook.py` | **Gate tested, and run on Colab by the maintainer (2026-11-30, stopped as designed); training cells untested** | `tests/test_notebook.py`: gate stops on the pilot and passes only on a threshold-meeting fixture; other cells syntax-checked only |
| Detection engine | `docs/DETECTION-ENGINE.md` | **Documented, not implemented** | Only the output-contract validator exists and is tested |
| Protected plugin integrity | `tests/test_protected_plugin.py` | Tested | Hashes match the baseline |
| CI | `.github/workflows/ci.yml` | Written; status after publishing is in the final report | Not yet run before the first push |
| Contributor docs and templates | `CONTRIBUTING.md`, `.github/…` | Written; the workflow is untested by an outside contributor | None |

## Not built (missing)
- Any trained model, rule module (citation resolver, claim-against-log checker), or tag-level detector.
- Human annotation, inter-annotator agreement, and real-world or licensed records.
- Non-English data; data tracks for code, UI, and media.
- A measured skill effect (with/without comparison).

## Unnecessary or duplicated
- The knowledge base (50 patterns as of the 2026-11-30 scope expansion) and the dataset taxonomy (30 tags) overlap on purpose: the taxonomy is the
  dataset's controlled vocabulary, and the knowledge base is cross-domain guidance. They are linked by
  `dataset_tags`, and `kb.py` checks the links.
- Skill references repeat some knowledge-base content in prose. This is accepted so the skill stays
  self-contained without a runtime dependency. A drift check between them does not exist yet.
