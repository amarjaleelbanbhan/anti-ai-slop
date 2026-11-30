# The skill applied to this project

On 2026-11-30 the `anti-ai-slop` skill's workflow (inspect, verify, improve, report) was applied to this
repository's own work while it was being built. This is a record of what that use caught. It is not a measured
evaluation: the reviewer is the same agent that wrote the work, which is a known bias. The independent check is
the eval suite in `evals/`, which has not yet been run.

## Findings that led to changes

| # | Where | Finding (skill rule) | Evidence | Fix |
|---|---|---|---|---|
| 1 | `tools/dataset/pilot_source.py` | Spans tagged `empty_framing` on 2 records whose `issue_tags` lacked it (internal inconsistency) | `validate_dataset.py`: `CRITICAL span_tag` on aislop-text-000001 and 000008 | Tags added; the validator now blocks this |
| 2 | `data/ANNOTATION_GUIDE.md` §12 | Three calibration record IDs pointed to the wrong records (invented detail, from writing IDs without checking) | A lookup showed 000033 = plain English, 000034 = list-heavy, 000040 = hedged brief, not the described cases | IDs corrected to 000032, 000033, 000036; `test_record_ids_cited_in_docs_exist` added |
| 3 | `tests/test_kb_and_contract.py` | A new assertion had an `or …` escape clause that could pass vacuously (TST-002: a test that cannot fail) | Code reading | Assertion simplified |
| 4 | `docs/ACADEMIC-PLUGIN-AUDIT.md` §7 | Said the plugin's evals were not run, but a project eval run had tried to start one (unverified status claim) | `claude plugin eval .` output named `audit-flags-chatbot-and-moreover` | Text corrected; the eval command now filters with `--case "aas-*"` |
| 5 | `evals/` | One case name collided with a protected-plugin case name (`no-invented-citations`) | Directory listing | Project cases prefixed `aas-` |
| 7 | Commit `19cdd15` | Committed while one test was failing: the command piped pytest into `tail`, which hid pytest's exit code (TST-001, an unverified pass) | Next test run: `1 failed, 128 passed` (`test_record_ids_cited_in_docs_exist` caught a non-existent example ID in the new guide) | Fixed in the next commit before pushing; checks now use pytest's own exit code |
| 6 | `tests/test_skill_validator.py` | An unreadable `if False else` construct in a test (padding, dead code) | Code reading | Rewritten |

## Claims checked and left as written
- Counts in `README.md` and `CHANGELOG.md` at the time of that review: 30 tags, 31 patterns in 13 categories, 21 sources, 8 references,
  4 eval cases, and 7 tags without examples. Each was recomputed from the files.
- "45 files" in the protected plugin: enforced by `tests/test_protected_plugin.py`.
- Every statement that something is "not run" or "not tested" (evals, notebook training cells, skill loading,
  claude.ai upload) was checked against what was actually run. They remain not run.

## What this does not show
It does not show that the skill improves another agent's output. That needs the with/without comparison from
`claude plugin eval . --case "aas-*"` (see `docs/installation.md`).
