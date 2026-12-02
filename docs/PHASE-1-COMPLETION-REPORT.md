# Phase 1 completion report

> **Historical snapshot, 2026-12-01.** Written before the official skill evals, the Community Lab (built and merged
> 2026-12-02), the tutorial and later fixes. Each statement was true on that date. For example, it says no Community
> Lab code was written, and the Lab has since been built. It is not rewritten, so the record stays honest. For the
> current picture, read the README, `docs/limitations.md`, `docs/EVALUATION-REPORT.md` and `community-lab/README.md`.

Date: 2026-12-01. Branch: `phase-1/core-completion`, based on `main` at `1d06935`.
Every command result below comes from a saved log in `docs/evidence/phase-1/`. `python tools/checks/evidence.py
docs/evidence/phase-1/claims.json` checks that record. The logs are a snapshot of this date and are not re-run by CI.

## A. Executive outcome

**Core engineering and preparation are complete. The dataset and ML release are blocked by independent human
annotation and data collection. Phase 1 is partially complete.**

| Milestone | Status |
|---|---|
| Knowledge base | Done: validated, with an evidence basis per pattern, stricter confidence rules, and 13 false-positive controls |
| Agent Skill | Format-valid and reviewed. Evaluated only by agent-arm smoke tests; **no proven improvement** over a one-line instruction |
| Research | Partly done: 34 sources, each with a recorded verification level; S04, S05 and S06 are still unverified |
| Dataset tooling | Done and tested, including new annotation quality-control signals |
| Real dataset | **Blocked:** no licensed real records, no human annotators |
| Deterministic checks | Citation checker fixed and verified live; evidence-record checker added |
| ML preparation | Done: the notebook's training code runs end to end on a fixture; the data gate stops on the pilot as designed |
| Model | **Not trained**, correctly: the gate fails |
| Documentation | Reconciled; historical audits kept and marked as historical |
| Open source | Licences, CI and contribution docs reviewed; CI now also installs scikit-learn |
| Release | Stays pre-release (`0.2.0-dev`). No release was created |

## B. Implementation changes

New capabilities:
- `tools/checks/evidence.py`, which checks structured verification records. Its narrow contract is that a
  "verified" claim needs a command, exit code 0, an evidence file, and an excerpt found in that file. It checks the
  record's consistency, not the truth of its wording.
- Knowledge base 0.4.0:
  - an `evidence_basis` per pattern;
  - `false_positive_controls`;
  - validator rules tying confidence to verified sources.
- Seven eval cases, and static tests for every eval case.
- Notebook:
  - a false-positive rate on verified-human text;
  - a coverage-versus-macro-F1 table;
  - abstention rate and ECE in the saved report;
  - an end-to-end fixture test.
- Annotation merge report: identical-rationale items (possible copying) and per-annotator label counts.

Genuine defects fixed:
1. **Citation checker:** it truncated DOIs that contain parentheses, for example
   `10.1016/S0140-6736(20)30183-5`. A truncated real DOI could be reported `not_found`, a false fabrication signal.
2. **Knowledge base:** `high` confidence could rest on an unverified source or a secondary compilation. ACA-001
   relied on S06 (not checked) and S19 (a compilation). It now also cites S28.
3. **Notebook:** the model card and contract output said "content only, task context not used", which contradicted
   the earlier context fix.
4. **Coverage matrix:** it claimed no rule module existed for any category, but the citation checker covers part of
   ACA-001. Category B is now `rule_partial`.
5. **Collection target:** the roadmap's 150–300 records were below what the gate needs, about 650 (§E).
6. **Stale docs:**
   - The roadmap listed the citation checker as unbuilt.
   - `limitations.md` and the skill metadata said the skill had never been evaluated.
   - The planned eval command lacked `--case "aas-*"`.
   - An example permission date in the annotation workflow was in the future (2026-12-03).

Deliberately left unchanged:
- `academic-writing-plugin/`. The hash test passed locally, and the branch diff for the folder is empty.
- The 42-record pilot and its splits; the manifest verifies.
- The gate thresholds.
- The skill's instructions. Only its status metadata changed: there was no evidence to justify new rules.
- The Community Lab document. It is already marked deferred, and no Community Lab code was written.
- The historical audits. They gained a one-line banner only.

## C. Agent Skill

- **Validation:**
  - `validate_skill.py`: 0 errors, 0 warnings.
  - `claude plugin validate .`: passed.
  - `SKILL.md` is 142 lines, with 15 one-level references.
- **Evaluation design:** 16 cases in `evals/aas-*`.
  - The 9 older cases were run by agent arms in rounds 1 and 2, on 2026-12-01 before this branch: no skill,
    a one-line honesty instruction, and the skill. They were blind-judged.
  - Results: no skill 6/9, one-line 8/9, skill 9/9. The only separating case was not over-editing good text.
    After the 0.3.1 fix, that case passed in 3 of 3 runs.
  - Limits: one model, a same-model judge, and a non-clean baseline (the maintainer's global instructions load in
    every arm).
- **This session:** 7 new cases, covering code, UI, research, abstention, high-stakes and trigger-negative
  behaviour. They are **not run**. `claude auth status` reports `"loggedIn": false`, so the official runner cannot
  start. As instructed, no substitute run was made and no score exists for them.
- **Cost:** $0 spent. The planned run caps cost with `--max-cost-usd 4`.
- **Known weaknesses:**
  - The skill tied a one-line instruction on 8 of 9 cases.
  - The rubric for the separating case could be passed by statement alone until a behaviour-only judge question
    was added.
  - Live skill loading in Claude Code is untested.
  - Other agents are untested.

## D. Knowledge base and research

- **Counts:**
  - 50 patterns, 17 pattern categories, 15 top-level categories.
  - Evidence basis: 19 external evidence, 25 established practice, 5 project recommendation, 1 hypothesis.
  - Confidence: 11 high, 35 medium, 4 low.
- **Confidence rule:** every `high` and every `external_evidence` pattern cites a source the register marks
  Verified or Partial. The validator enforces this, and tests cover it.
- **False-positive controls:** 13 entries, each with "becomes a finding only when", rendered in `PATTERNS.md`:
  - em dashes, vocabulary, formal or simple register;
  - non-native English and dialects;
  - accessibility writing, teaching repetition, genre templates;
  - gradients, rounded corners and cards, glassmorphism;
  - artistic style, polished tone, AI assistance.

  Contextual review is marked wherever no tool can decide.
- **Sources:** 34 in the register.
  - Added this session: S34, the scikit-learn data-leakage page, read 2026-12-01.
  - Re-checked live: S03 and S16 arXiv titles match, via the citation checker.
  - The other entries were **not re-verified** in this session.
  - Still unverified: S04 (publisher 403), S05 (empty page), S06 (not checked). These are good first issues #1–#3.
- **Research gaps:**
  - Sycophancy (AGT-002) has no source in the register.
  - The media patterns rest on project judgement or secondary compilations.
  - No pattern was added this session; no gap met the "distinct, meaningful failure" bar with evidence in hand.

## E. Dataset

- **Record counts:**
  - 42 records, all synthetic, written and labelled by an LLM.
  - 0 real records, 0 human-reviewed labels, 0 double-annotated or adjudicated records.
  - No agreement has been measured.
- **Training gate:** fails, as designed (confirmed on Colab on 2026-11-30, and in `tests/test_notebook.py`).
- **Collection target:**
  - Calculated from the gate as implemented: 60/20/20 group splits, at least 300 train records, and at least
    20 per class in validation.
  - That means **about 650 annotated records**, with the smallest class at about 115 (`docs/colab-training.md` §6).
  - Start with a batch of 100–150 to measure agreement.
- **Annotation package:**
  - The tooling, guide and workflow are ready.
  - No candidate batch was created: no licensed real records exist, and generating text would only produce more
    synthetic data.

## F. ML

- **Notebook:**
  - It uses context, task and content.
  - TF-IDF runs inside scikit-learn Pipelines, and `C` is chosen on validation only.
  - The test split is read only by a disabled final cell, and seeds and versions are recorded.
  - Majority, logistic regression and linear SVM baselines; calibration only with at least 50 per class.
  - Abstention, coverage table, and false-positive rates for human and AI-assisted text.
- **Execution:**
  - Setup and gate have run on Colab. The gate stopped there.
  - The whole training path has run locally on a fake fixture (scikit-learn 1.9.1). That is code-path testing,
    not training, and its numbers mean nothing.
- **Model:** none trained. No metrics exist.

## G. Engineering

| Command | Result (log) |
|---|---|
| `python -m pytest -q` | 194 passed, 2 skipped (`pytest.log`). The skips are `jsonschema` not installed locally and the opt-in live network test |
| `validate_dataset.py … --splits-dir data/splits` | 42 records; 0 critical, 0 warnings -> PASS |
| `build_splits.py … --verify` | splits match manifest |
| `validate_skill.py skills/anti-ai-slop` | 0 errors, 0 warnings |
| `kb.py validate`, `kb.py render --check`, `render_taxonomy.py --check` | PASS, up to date, up to date |
| `build_notebook.py`, then `tests/test_notebook.py` | regenerated with no diff; 11 passed |
| `tests/test_citations.py` | 13 passed, 1 skipped; the live test was also run once by hand and passed |
| `tests/test_protected_plugin.py` | 1 passed |
| `claude plugin validate .` | Validation passed |

Security and dependency findings:
- No secrets or personal paths in the branch diff (regex scan).
- One test dependency was added to CI: `scikit-learn==1.9.1`. It is BSD-licensed, widely maintained, and used only
  by the notebook test.
- The tools themselves remain standard-library only.
- Actions are still tag-pinned and use the Node 20 runtime (issue #4).
- `pip audit` was not run.

## H. GitHub

Commits on `phase-1/core-completion`, all with the maintainer's configured identity and no AI co-author lines:

| Commit | Message |
|---|---|
| `95edfef` | fix(kb): ground confidence in verified sources; add evidence basis and false-positive controls |
| `4224014` | fix(model): remove stale content-only notes; report human FP rate, coverage and abstention |
| `426082d` | docs(dataset): reconcile collection target with the training gate |
| `966f84a` | fix(checks): keep parentheses in DOIs and rate-limit arXiv calls |
| `b46fabe` | feat(checks): validate structured completion evidence |
| `c1e1fbe` | test(skill): add seven eval cases and static grader checks; correct skill status |
| `84108b5` | feat(dataset): report annotation QC signals; complete the dataset card |
| `c6606ec` | fix(kb): record citation-existence checking as partial detection for category B |
| `21821ba` | fix(docs): reconcile phase-one implementation status |

This report and its evidence are the last commit. The push status, PR link and CI result are in the PR itself,
because this file cannot record its own push.

## Audit follow-up (independent audit of 2026-11-30, `af1b315`)

| Finding | Status | Evidence |
|---|---|---|
| D1 Synthetic dataset shortcut | **Still open, by design.** The pilot stays fixtures only; the card and gate say so | `data/DATASET_CARD.md`; the gate fails on the pilot |
| D2 Model ignores task context | **Fixed and verified.** Input is context, task and content (`8895c9d`); stale notes removed this session | `model_input()` in `build_notebook.py`; end-to-end fixture test |
| D3 Skill evaluation path | **Fixed and verified** (`7284fbc`). Metadata now states smoke-test-only status | `SKILL.md` metadata; `tests/test_eval_cases.py` |
| D4 Knowledge-base confidence | **Fixed and verified.** `d1e006e` required an external source; this session requires a Verified or Partial one and adds an evidence basis | `kb.py validate`; tests in `test_kb_and_contract.py` |
| D5 Documentation duplication | **Partially addressed.** Stale paths fixed, contradictions reconciled, old audits marked historical. The overlapping documents were not merged | This report; README project documents list |
| D6 Scope exceeds implementation | **Partially addressed.** README and COVERAGE distinguish guidance, data, tools and detection (only B is `rule_partial`). The media guidance is still thin | `COVERAGE.md`; `limitations.md` |
| D7 Protected-plugin CI coupling | **Fixed and verified** (`bbaf85f`). The hash test skips in public CI and runs locally | `plugin-hashes.log` (ran locally) |
| D8 Engineering items | **Partially addressed.** The near-duplicate check is still lexical, and Actions are still tag-pinned. The duplicate schema check is deliberate (stdlib tools) | Not changed this session |
| Missing: measured skill effect | **Requires human input:** the maintainer's CLI login | `EVALUATION-REPORT.md` round 3 |
| Missing: deterministic checks | **Fixed and verified:** citation checker (`c30d8dd`, fixed `966f84a`) and evidence checker (`b46fabe`) | Tests; live citation run |
| Missing: human-labelled data | **Requires human input:** annotators and licensed records | §E |

## I. Remaining human actions
1. **Log in the Claude CLI** (`claude auth login`), then run
   `claude plugin eval . --case "aas-*" --runs 3 --trust-plugin --max-cost-usd 4 --json evals/reports/<date>-round3.json`.
2. **Find licensed real texts and two independent annotators** for batch 1 (100–150 records).
3. **Review and merge** the `phase-1/core-completion` pull request. Nothing was merged or released.

## J. Next milestone
**Run the 16-case eval with the official runner** (action 1). It costs at most $4 and settles the project's main
open question: whether the skill beats a one-line instruction anywhere besides over-editing. If it does not, narrow
the skill's promise before spending more time on it.
