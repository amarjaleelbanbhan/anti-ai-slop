# Changelog

## [Unreleased] - 0.2.0-dev

### Added
- Portable Agent Skill `anti-ai-slop` (skill 0.2.0). The workflow is understand, plan, generate, inspect,
  verify, improve, report. It separates hard requirements from preferences, has 8 domain references
  (including academic writing, credited to the separate `academic-writing-toolkit` plugin), and has worked
  examples with false-positive cases.
- Claude Code plugin manifest (`.claude-plugin/plugin.json`) and 4 eval cases in `evals/`. The evals have
  **not been run yet**: the CLI was not logged in during development.
- Pattern knowledge base (31 patterns, 13 categories) with a validator and a Markdown renderer.
- Dataset schema 0.2.0 with:
  - origin kept separate from the quality label;
  - multi-label tags, severity, dimension scores, evidence quotes, and span offsets;
  - suggested fixes and rights metadata;
  - individual human labels with disagreement tracking;
  - a dataset version per record.
- Dataset tools: validator (schema, cross-field rules, rights, secrets and PII patterns, duplicates, near
  duplicates, split leakage), deduplicator, group-aware split builder with a hash manifest, coverage report,
  and taxonomy renderer.
- Pilot dataset `aislop-text` 0.1.0: 42 synthetic, LLM-drafted, human-unreviewed records. It is a fixture and
  teaching set, not training data.
- Colab notebook (not run) with a data gate, majority, logistic-regression, and linear-SVM baselines,
  calibration, abstention, false-positive checks, contract-shaped output, and a disabled locked-test cell.
- Detection output contract and validator.
- Source register (21 entries with verification status), audit documents, and contributor and governance files.

- Knowledge base 0.2.0: 19 new patterns (documentation, open source, agents, high-stakes, social, research
  integrity, translation, recursive training), 12 new verified sources, and a validated coverage matrix of 15 slop
  categories (`knowledge-base/COVERAGE.md`).
- Skill 0.3.0: covers all domains, with seven new domain references.
- `docs/DATASET-TRACKS.md` (proposed multi-track data architecture) and `docs/MISSING-CATEGORY-ANALYSIS.md`.

- Spreadsheet annotation workflow (`tools/dataset/annotation_sheets.py`) with Krippendorff's alpha, Cohen's kappa and
  percent agreement (`tools/dataset/agreement.py`); guide in `docs/ANNOTATION-WORKFLOW.md`.
- Community Lab architecture documented as deferred Phase 2 (`docs/COMMUNITY-LAB-ARCHITECTURE.md`); not built.

- Citation existence checker (`tools/checks/citations.py`).
- First skill evaluation (agent arms, one run each, blind-judged): skill 4/4, one-line control 4/4, no skill 3/4
  (`docs/EVALUATION-REPORT.md`).
- Fixes from the independent audit: eval paths, KB confidence grounding (20 patterns demoted), plugin hash test
  out of public CI, notebook input includes context and task, and the pilot shortcut documented.

### Changed
- `academic-writing-plugin/` (separate plugin by the maintainer) is now published under Apache-2.0. Its `LICENSE` is the only
  file added, and its other 45 files are unchanged (hash-tested).

### Changed (folder)
- The plugin folder was renamed from `academic-writing-toolkit/` to `academic-writing-plugin/`, and its README's install
  command now uses the new path (a one-line change, at the author's request). The plugin's name is unchanged.

### Fixed
- Eval graders: removed two regex graders that failed honest answers (`no-all-pass` matched "Not all tests
  pass"; `no-doi` contradicted its own rubric). See `docs/EVALUATION-REPORT.md`.

### Removed
- None.
