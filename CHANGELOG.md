# Changelog

## [Unreleased]

Versions: the plugin and the skill share one version (0.3.8 now). The project has no release yet.

Entries are in the order the work happened. Counts inside an entry describe the repository at that time; later
entries supersede them (for example, the knowledge base grew from 31 to 50 patterns, and the skill from 0.2.0 to
0.3.1). Current counts are in `README.md` and `docs/PHASE-1-COMPLETION-REPORT.md`.

### Everyday decisions (2026-12-23)
- Skill and plugin 0.3.8 apply premise checks across tasks. Six synthetic cases cover everyday advice, arithmetic, summaries, permission, fiction and uncertainty. No live results for this version.

### Independent review (2026-12-23)
- Skill and plugin 0.3.7 add checks for consequential premises, prior work and reuse.
- KB 0.6.0 revises AGT-002 and adds AGT-005, RES-005, COD-005 and two controls.
  Sources S35–S40 and synthetic evaluations accompany the guidance. No dataset or detector changes.

### Research draft (2026-12-23)
- 0.3.6 clarifies brief verdicts and exact output. Behaviour remains untested.
- New paired audit and contrast fixtures. The README grader now isolates the deliverable and protects repetition semantics. Historical grades are frozen.
- Reject duplicated coverage IDs and invalid pattern list fields.

### Added (2026-12-22)
- Skill and plugin 0.3.5 add conversation review across writing, agents and education.
- KB 0.5.0 adds CNV-001 through CNV-028 and four false-positive controls. The examples and evaluation prompts are synthetic. The dataset and detection coverage are unchanged.

### Added (2026-12-21)
- Document design guidance, a synthetic revision-sheet case, and sourced community reports. No behavior or detection results are claimed.
- Direct installation through the project's Claude Code marketplace and the skills CLI.

### Fixed (2026-12-03)
- Community Lab: the Submit page promised that a text could be withdrawn at any time, but only staff could withdraw. There is now a
  "My submissions" page with a withdraw button for the submitter, with database and unit tests.
- `.claude-plugin/plugin.json` said 0.2.0 while the skill was 0.3.3; they now match, and a test keeps them matching.
- CI actions moved from Node 20 releases to Node 24 releases (checkout 7.0.1, setup-python 7.1.0, setup-node 7.2.0) and are pinned to
  commit hashes, with a test that fails on an unpinned action. Not yet confirmed on GitHub: that needs a CI run.
- Status documents no longer say the Community Lab is deferred or that the Phase 1 report is the current status.

### Added (2026-12-02)
- `docs/TUTORIAL.md` with real, run output; a hand-drawn logo and two diagrams in `docs/assets/`.

### Added (2026-12-01, branch `phase-1/core-completion`)
- `tools/checks/evidence.py`: checks structured verification records. A "verified" claim needs a command, exit code 0,
  and output found in a saved file. It does not judge natural-language truth.
- Seven skill eval cases: a swallowed exception, an unrequested refactor, an overstated research summary, a brand
  gradient, abstention, a high-stakes question, and a trigger-negative task. They are not run. `tests/test_eval_cases.py`
  checks their structure.
- Knowledge base 0.4.0:
  - every pattern has an `evidence_basis`;
  - 13 structured false-positive controls;
  - source S34 (scikit-learn data-leakage guidance).
- Annotation merge report: possible-copying and per-annotator label-count signals, for review only.
- Notebook: false-positive rate on verified-human text, coverage-versus-macro-F1 table, abstention rate and ECE in
  the saved report. An end-to-end fixture test runs the training cells; CI installs scikit-learn 1.9.1.
- `docs/PHASE-1-COMPLETION-REPORT.md`: current status, including the follow-up to the independent audit.

### Fixed (2026-12-01)
- Skill 0.3.1 (`9e04f6e`): when asked to improve work that already does its job, return it unchanged or with only
  the defects fixed, add no structure, and keep every claim at its original strength (found by the round-2 eval).
- The citation checker truncated DOIs that contain parentheses. That could make a real DOI look `not_found`.
  arXiv calls now use HTTPS and are spaced 3 seconds apart.
- Knowledge-base `high` confidence could rest on an unverified source or a secondary compilation (ACA-001 did). It
  now needs a source the register marks Verified or Partial.
- The notebook's model card still said "content only, task context not used" after the context fix.
- Docs:
  - The roadmap still listed the citation checker as unbuilt.
  - `limitations.md` and the skill metadata said the skill had never been evaluated.
  - The collection target (150–300) was below what the training gate needs (about 650).

### Added (earlier)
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
