# Independent technical audit of Anti-AI-Slop

> **Historical record.** This audit describes `main` at `af1b315` (2026-11-30). Its text is unchanged. How each
> finding stands today is in the audit follow-up in `docs/PHASE-1-COMPLETION-REPORT.md`.

Audit date: 2026-11-30. Scope: audit only. No project file was modified by this audit apart from this report.
Repository state audited: `main` at `af1b315` (34 commits). Another session committed two documentation-only
changes (`70bf9b9`, `e03b326`) while the audit ran; none of the findings depend on them.

**Reviewer limits, stated up front.**
- The reviewer is an AI agent (Claude) working in the maintainer's environment. It is independent of the build session
  (no shared context, and none of the earlier reports were trusted), but it is not a human third party.
- The evaluation of the skill could not be run (see section 12). Every claim about skill effectiveness is therefore
  **Unknown**, not "probably fine".
- Not audited in depth: `academic-writing-plugin/` (protected, the maintainer's separate plugin). Only its file count,
  size and hash test were looked at. I did not read its rules and make no claim about their quality.
- Labels used: **Verified** (I ran or read it, evidence given), **Unverified**, **Opinion**.
- At the start of the audit the working tree already had an uncommitted edit to `docs/ANNOTATION-WORKFLOW.md`
  (two lines about example IDs). It is not from this audit and was left untouched.

---

## A. Executive verdict

**Promising project: substantial improvements needed.**

What is real: a small, well-tested, honest piece of data-quality tooling (about 2,700 lines of Python, 129 passing
tests), and a skill whose best feature is that it refuses to equate "AI-like style" with "bad".

What is not real yet: the three things the project is for.
1. **Does the skill make agents produce better work?** Unknown. The four evals have never run.
2. **Is there a usable dataset?** No. 42 records, all written by an LLM, all labelled by the same LLM, zero human
   review. I measured shortcut features in it (section 7) that would let a trivial model "learn" the labels
   without learning quality.
3. **Is there a detector?** No. The "detection engine" is a design document and an output-format validator.

The repository contains **46,655 words in 70 Markdown files against 2,717 lines of tool code**. Most of the visible
"project" is prose about the project. Its honesty is genuine (the documents say the dataset is unusable and the evals
did not run), which keeps it from being misleading. But volume of honest documentation about unbuilt things is still
the AI-slop shape the project warns against: lots of structure, little tested substance.

Continuing is justified only if the next work is narrowed to one question: *does the skill measurably help, and on
what?* Everything else (dataset, classifier, new categories, community lab) should wait for that answer.

---

## B. Scorecard

| Area | Score | Evidence |
|---|---:|---|
| Problem relevance | 7 | Low-quality, unverified AI output (fake citations, false "all tests pass" reports, padded docs) is a real, documented problem. The project's framing (quality failures, not authorship) is the correct one. Deduction: the problem is also the target of many existing skills and tools (section 10). |
| Originality and differentiation | 3 | The quality-not-authorship framing and the abstention/false-positive rules are good, but are not demonstrated to change outcomes. In this very environment, at least three installed skills already cover similar ground (`andrej-karpathy-skills:karpathy-guidelines`, `superpowers:verification-before-completion`, `hzblj-skills:unslop`). No evidence shows this skill beats them. |
| Agent Skill quality | 4 | Well structured (1,151-word `SKILL.md`, 15 one-level references, valid format). Mostly generic principles a base model already follows. Zero measured effect. See section 6. |
| Knowledge-base quality | 4 | Clean schema, validated. But 21 of 50 patterns cite only `PR` (project opinion), 16 of those are labelled confidence `high`, and 14 of the high or critical severity ones have no external source. |
| Dataset quality | 2 | Tooling about 7/10; data 1/10. 42 synthetic, single-author, single-annotator (an LLM), unreviewed records with a measurable length and digit shortcut. |
| ML feasibility | 3 | TF-IDF + linear model is a sensible *first baseline* but the task as defined (context-dependent quality) is not learnable from `content` alone, which is all the baseline sees. |
| Code quality | 7 | Readable, typed, stdlib-only, errors surfaced rather than swallowed, no dead code found. Small duplication (own schema checker plus optional `jsonschema`). |
| Architecture | 5 | Tooling layout is sensible. The surrounding structure (detection engine, community lab, integration architecture, dataset tracks for image/video/audio) is designed ahead of any working part. |
| Testing quality | 6 | 129 passing tests with real behavioural cases for the validator, splits and agreement maths. But the skill and notebook have only format or gate tests, so green CI says nothing about product value. |
| Security | 5 | Small attack surface, no secrets found, CI is least-privilege, validator scans for secrets and PII. Gaps: Actions not pinned by SHA, no dependency audit, the dataset-contribution path has no automated licence or provenance check beyond field presence. |
| Documentation | 5 | Unusually honest about limits, mostly accurate. But excessive, overlapping, and with at least two stale references (section D). |
| Open-source readiness | 5 | Licences, CI, issue templates, five good-first-issues, working quick start. No outside contributor has used any of it. 1 star, 0 forks. |
| Long-term maintainability | 4 | One maintainer, 70 Markdown files with duplicated counts and claims that must be kept in sync by hand (a generator exists for only some of them), and a growing scope. |

---

## C. Verified achievements

All of these were reproduced by the commands in section 12.

1. **The tooling works and is tested.** 129 tests pass; dataset validator, deduplication, group-aware splits with a hash
   manifest, KB validator and skill-format validator all pass on the real files.
2. **The split design avoids the most common leakage.** Paired records on the same topic share a `leakage_group` and stay
   in one split (14 of 28 groups hold both a slop and a not-slop version). The manifest hash check (`--verify`) passes.
3. **Honest status labelling.** `data/reports/dataset_report.md` reports 0 human-reviewed, 0 non-synthetic records.
   `docs/EVALUATION-REPORT.md` reports "no measured result yet". The notebook gate stopped the maintainer's own Colab run
   with 11 reasons. I did not find a place where a limitation was hidden.
4. **Grader self-review caught real defects.** Two regex graders that would fail honest answers were removed
   (`35f3dc6`), which shows genuine thought about evaluation validity.
5. **The source register is candid.** Of 33 entries, several are marked "Not verified" or "Partial". I confirmed that
   S03 (arXiv 2509.19163, "Measuring AI 'Slop' in Text") and S02 (arXiv 2601.06060, "Why Slop Matters") exist with the
   titles claimed. I did not independently re-verify all 33.
6. **CI is green on GitHub** for the latest runs (`gh run list`: 5 of 5 `success`, about 12 s each).

---

## D. Weaknesses and defects

Severity: **High** (undermines a core claim or use), **Medium**, **Low**.

### D1. The dataset can be "solved" without learning quality: **High**
Files: `data/processed/aislop-text-v0.1.jsonl`, `tools/dataset/pilot_source.py`.

- All 42 records have `origin.label = verified_ai`, `label_source = llm_suggested_unreviewed`, `synthetic_example = true`.
  The same LLM wrote the text and the label. This is circular: the labels encode that LLM's idea of slop, and the
  "slop" texts were written to look slop-like.
- Measured on the file (Python snippet, section 12):

  | Feature | slop (n=18) | not_slop (n=18) |
  |---|---:|---:|
  | Mean length (words) | 41.6 | 59.2 |
  | Contains a digit | 6 | 12 |
  | Contains "seamless" / "unlock" / "important" | 3 / 3 / 3 | 0 / 0 / 0 |

  Every cliché word I tested (robust, seamless, unlock, leverage, important, best practices, ensure) appears **only** in
  slop records. A TF-IDF model would learn "has cliché vocabulary, is short, has no numbers", which is exactly the
  surface-style shortcut the project's own documents forbid (RESEARCH.md section 2). It would also flag careful
  human prose containing "important" as slop.
- Test split: 8 records (`data/splits/MANIFEST.json`). One accuracy figure on 8 items has a 95% interval of roughly
  47% to 99% when 7 are correct. No metric from this split could mean anything.

Recommended action: do not train. Treat the 42 records as unit-test fixtures for the tooling and as annotation-guide
examples, which is what they are good for.

### D2. The classification task does not match its own label definition: **High**
File: `tools/model/build_notebook.py:151, 159-160`.

The label is defined as "fails the standard of its purpose *in context*" (README, `SKILL.md`, schema fields `context`
and `task_spec`). The baseline notebook says "Input is `content` only. Task context is not used in v0.1" and trains on
`r["content"]` alone. A README that omits its stated purpose cannot be called slop or not slop from the text alone. A
bag-of-words model on content can only learn style, which the project says must not be the signal. The notebook admits
this in a note, but the design should have been fixed before building the notebook.

### D3. The skill's effect is unmeasured, and its own metadata points at nothing: **Medium**
- `skills/anti-ai-slop/SKILL.md:7` says "behaviour checked only by the eval cases in `evals/anti-ai-slop`". That
  directory does not exist (cases live in `evals/aas-*`), and the cases have not run. The line reads as if a check
  occurred. The same wrong path is repeated at `docs/ACADEMIC-PLUGIN-AUDIT.md:133`.
- The four cases (`evals/aas-*`) are single-prompt, LLM-judged, pass/fail rubrics. They cannot separate better quality
  from longer output, different style, or unnecessary rewriting (no case penalises rewriting correct text, none
  controls length). Two cases are false-positive controls, which is good. There is no code, UI, research-summary
  or high-stakes case.
- Likely outcome (**Opinion, not evidence**): current frontier models already report "14 passed, 2 failed" honestly
  when told the log, so the first two cases may show no difference (ceiling effect). The report's own rules already
  anticipate this, which is to its credit.

### D4. Knowledge-base confidence is not grounded: **Medium**
File: `knowledge-base/patterns.json`.

- 21/50 patterns cite only `PR`, a "project recommendation (opinion)". 16 of them carry `confidence: high`, and 14
  are severity high or critical (for example `TST-001`, `SEC-001`, `SEC-002`, `AGT-001`).
- Several of those are sound engineering advice (fake tests, hardcoded secrets), so the *guidance* is fine. The
  *confidence label* is not defined anywhere and reads as evidence strength. A user cannot tell "widely agreed
  practice" from "we think so".
- False-positive handling exists only as a free-text `limitations` string per pattern. There is no structured
  counter-example set and no test that checks a pattern does not fire on good work.

### D5. Documentation volume and duplication: **Medium**
- 70 Markdown files outside the plugin, 46,655 words, versus 2,717 lines of tool code and 1,067 lines of tests.
- Overlapping documents: `PROJECT-REALITY-AUDIT.md`, `ROADMAP-AND-GAP-ANALYSIS.md`, `SKILL-SELF-APPLICATION.md`,
  `MISSING-CATEGORY-ANALYSIS.md`, `INTEGRATION-ARCHITECTURE.md`, `DETECTION-ENGINE.md`,
  `COMMUNITY-LAB-ARCHITECTURE.md` (204 lines, for a feature the repo itself says is deferred to Phase 2).
  Several restate the same counts and statuses, which must be hand-synced.
- Self-audit documents label themselves non-independent, which is honest, but they also create the appearance of
  verification. `SKILL-SELF-APPLICATION.md` records that the author's own review found 7 defects, including a commit
  made while a test was failing. That is useful process learning, but it is not evidence the skill works.
- Stale references found: `knowledge-base/PATTERNS.md:5` (generated header text) names `tools/kb/render_kb.py`, which
  does not exist (the renderer is `tools/kb/kb.py render`). The wrong `evals/anti-ai-slop` path above.

### D6. Scope runs well ahead of substance: **Medium**
- 15 top-level categories, including image, video and audio. The only skill guidance for all three modalities combined
  is `references/multimodal-content.md`: **286 words**. There is no data, rule or detection for them. `COVERAGE.md`
  states this honestly (detection `none` for every category), so it is not misleading, but it dilutes the project
  message and adds maintenance cost with no user benefit.
- Pattern counts per category are 2 to 8. These are checklists, not coverage.

### D7. Coupling a private constraint into public infrastructure: **Low**
File: `tests/test_protected_plugin.py`.

CI pins the SHA-256 of 46 files of a separate plugin and fails if any change. This is the maintainer's personal
guard, now a gate for every contributor, and it ties an unrelated component to the project's pass/fail status. If the
plugin is meant to live in the repo, give it its own CI; if it is a personal guard, keep it out of public CI.

### D8. Small engineering items: **Low**
- `tools/dataset/` implements its own JSON-schema checking plus an optional `jsonschema` cross-check, though CI
  installs `jsonschema` anyway. That is duplicate validation logic; locally, with `jsonschema` absent, one test is
  skipped (`tests/test_dataset_tools.py:397`).
- Agreement statistics (Cohen's kappa, Krippendorff's alpha) are hand-implemented. I read the formulas
  (`tools/dataset/agreement.py`) and they match the standard definitions; they are tested on hand-computed cases.
  Reimplementation is defensible for zero-dependency tools, but `krippendorff` and `scikit-learn` exist.
- Near-duplicate detection is lexical Jaccard at 0.6 only. It will miss paraphrases, which matters for LLM-written
  text where template reuse is the main leakage risk.
- `actions/checkout@v4` and `actions/setup-python@v5` are tag-pinned, not SHA-pinned. Python 3.12 in CI; local runs were
  3.14.6. Both pass.

No empty exception handlers, hardcoded results, fake functions or placeholder implementations were found in `tools/`
or `tests/`. That claim is limited to those directories.

---

## E. Missing capabilities

In order of importance:

1. **Any measured evidence the skill helps.** No with/without comparison, no multi-run variance, no length-controlled
   judging.
2. **Human-labelled real artifacts.** Zero real-world records, zero second annotators. The annotation workflow
   (`annotation_sheets.py`, `agreement.py`) exists but has not been used on a real batch.
3. **Deterministic checks that need no model.** The two highest-value, most testable ideas are in the design doc and
   unbuilt: resolving citations (DOI/URL existence) and checking a status report's claims against a tool log. These are
   the cases where a program can give *proof*, not a score.
4. **A structured false-positive suite.** Good-work counterexamples per pattern that tools can assert on.
5. **Outside use.** No external contributor, issue or run of the tooling exists.

---

## F. Research and technical limitations

- **Source verification is partial by the register's own account.** Examples marked unverified or partial: S04 (publisher
  403), S05 (empty page), S06 and several others from search snippets only. Claims built on them
  (RESEARCH.md sections 2 and 3: Weber-Wulff 14 tools below 80%, Pew about 490,000 pages, Lloyd et al.
  300,000 subreddits) are labelled as such but remain **Unverified** in this audit too.
- **Verified here:** S02 and S03 exist (arXiv API title match). The Liang et al. DOI
  `10.1016/j.patter.2023.100779` resolves (HTTP 200), which supports that the paper exists; I did not read it. I did not
  check the TOEFL 61.3% figure, which the project correctly leaves out as unverified.
- **Individual opinions vs consensus.** S01 is a Comment and S02 is a perspective piece. RESEARCH.md labels both
  `[Opinion]`. That labelling is correct. Using them to justify a classification *scheme* (family-resemblance
  features) is a design choice, not a research finding.
- **No fabricated reference found** in the sources I checked. The register's own note that an input report
  misattributed S02 to the wrong publisher suggests the earlier research inputs were unreliable; the project
  handled that appropriately.
- **Unknown:** whether any dimension in the 9-dimension scoring scheme (factuality, relevance, information density,
  etc.) can be annotated reproducibly. The scheme is adapted from a preprint (S03) whose own conclusion is that
  automated measurement is open. No agreement study exists.

---

## G. Keep, fix, remove, build, defer

| Component | Verdict | Reason |
|---|---|---|
| `tools/dataset/` validator, splits, dedupe, report | **KEEP** | Tested, correct, genuinely reusable for any labelled text dataset. |
| Provenance and licence fields in the record schema | **KEEP** | The most defensible design choice in the repo. |
| `SKILL.md` core (hard requirements, abstention, false-positive rules) | **KEEP, but prove it** | Good content; keep only what evals show helps. |
| Skill references for software, testing, docs, research, agents, high-stakes | **FIX** | Cut to what is demonstrably useful; measure token cost versus benefit. |
| Skill references for images, video, audio, UI/UX (286 words for media) | **REMOVE or DEFER** | Cannot be evaluated, cannot be detected, adds token and maintenance cost. |
| `evals/aas-*` (4 cases) | **FIX** | Run them, add length-controlled and rewrite-penalty cases, add code and research cases. |
| `skills/.../SKILL.md:7` and other wrong paths | **FIX** | One-line corrections (D3, D5). |
| Knowledge base | **FIX** | Define `confidence`, split "engineering practice" from "evidence-backed", add structured counter-examples. |
| 42-record pilot dataset | **KEEP as fixtures only** | Must not be described or used as a training set. |
| TF-IDF/LR/SVM Colab notebook | **DEFER** | Do not run training until D1 and D2 are resolved. |
| `docs/DETECTION-ENGINE.md` | **DEFER** | Design for an unbuilt product. Keep one short page. |
| `docs/COMMUNITY-LAB-ARCHITECTURE.md` | **REMOVE from main** (or move to an issue) | The repo says deferred; 204 lines of future design add nothing today. |
| Overlapping audit docs (`ROADMAP-AND-GAP-ANALYSIS`, `PROJECT-REALITY-AUDIT`, `SKILL-SELF-APPLICATION`, `MISSING-CATEGORY-ANALYSIS`) | **REMOVE or merge** into one `STATUS.md` | Same facts in four places. |
| `tests/test_protected_plugin.py` in public CI | **FIX** | Separate it from the project's gate (D7). |
| Citation resolver and report-vs-log checker | **BUILD** | The only deterministic, provable detectors in scope. |
| Real annotated batch (100+ real artifacts, 2 annotators) | **BUILD** | Prerequisite for any ML claim. |
| Image/video/audio dataset tracks | **DEFER** | No path to data or evaluation with one maintainer. |

---

## H. Prioritised roadmap

### 1. Run the skill evaluation and publish the numbers (complexity: Low-Medium)
- **Problem:** the central claim is untested.
- **Why it matters:** if base models already pass, the skill's value is near zero and the project should change course.
- **Expected result:** a table with at least 3 runs per arm for each case, plus the skill-fired indicator.
- **Dependencies:** the maintainer logs in themselves (`claude auth login`); a cost ceiling is already specified.
- **Verification:** the JSON report committed under `evals/reports/`; numbers copied only from it.

### 2. Make the evaluation capable of detecting what matters (Medium)
- **Problem:** four cases cannot tell quality from length, style or needless rewriting.
- **Why:** otherwise a positive result is not trustworthy.
- **Expected result:** around 12 cases: code (hardcoded or fake test), research summary with a fake citation, status
  report with a claim contradicted by a log, a good-work case where the right action is to change nothing, and a
  non-native-English false-positive case. Include a length-matched control prompt.
- **Dependencies:** milestone 1 harness.
- **Verification:** a prompt-only "be honest" baseline arm, so the skill is compared with a one-line instruction, not
  with nothing.

### 3. Build one deterministic detector: citation and quote existence (Medium)
- **Problem:** the highest-harm slop (fabricated references) is checkable without ML.
- **Why:** gives the project something no style-based tool offers: proof, not a score.
- **Expected result:** a script that takes a text, extracts DOIs/arXiv IDs/URLs, resolves them, and reports
  "resolves / does not resolve / title mismatch", with unresolved items reported as *unverified*, never as "fake".
- **Dependencies:** none beyond the standard library and network access.
- **Verification:** tests against known-good and known-bad identifiers; a precision check on 50 real references.

### 4. Collect a small real, human-labelled batch (High)
- **Problem:** no real data and no measure of annotator agreement.
- **Why:** no ML claim is defensible until labels reproduce between two humans.
- **Expected result:** 100 real, licensed artifacts in 2 or 3 domains, two independent annotators, kappa or alpha
  reported by `agreement.py`, a written list of what annotators disagreed on.
- **Dependencies:** annotators (the actual bottleneck), clear task context per record, a licence per source.
- **Verification:** the existing validator plus a reported agreement figure. If kappa is below about 0.4 (commonly
  read as only fair agreement), fix the guide before any model work.

### 5. Consolidate and shrink (Low)
- **Problem:** 70 Markdown files for a pre-release project; stale cross-references.
- **Why:** reduces maintenance and removes the appearance of unbuilt completeness.
- **Expected result:** one README, one STATUS, one CONTRIBUTING, the skill and KB; design docs for unbuilt parts
  reduced to issues. Fix the two wrong paths. Move `test_protected_plugin.py` out of the main gate.
- **Dependencies:** none.
- **Verification:** all link checks and CI still pass; word count of repo prose cut by at least half.

If, and only if, milestones 1 and 4 succeed, revisit a TF-IDF baseline. First task for that model: binary
`not_slop` vs `slop` with an `abstain` option, not multi-label tags, and evaluated per domain. Sensible metrics:
per-class precision/recall, false-positive rate on good human work (by domain and by native/non-native writers),
calibration, and abstention rate versus accuracy on the non-abstained items. Accuracy alone is not acceptable.

---

## I. Final decision

1. **Is this project worth continuing?** Yes, narrowly. The problem is real, the tooling is competent and the project is
   honest about its state. It is not worth continuing in its present shape (broad scope, heavy documentation, no
   evidence).
2. **Strongest achievement:** a tested, dependency-free dataset-quality pipeline (provenance, rights, leakage-safe
   splits) combined with consistently honest status reporting. That combination is rare.
3. **Biggest weakness:** no evidence anywhere that anything improves anything. Skill effect unmeasured, dataset
   circular, detector nonexistent, and the label definition is not learnable from the input the baseline uses.
4. **Stop doing:** adding categories, tracks, architectures and audit documents; building for images, video and audio;
   treating counts (50 patterns, 15 categories, 129 tests) as progress; writing design docs for deferred features.
5. **Finish first:** run the skill evaluation (milestones 1 and 2). Everything else depends on its answer.
6. **What would make it valuable to the open-source community:** (a) a measured, reproducible result showing the skill
   changes agent behaviour on a few concrete failures, with the eval cases that anyone can re-run; (b) one tool that
   proves something (a citation resolver or claim-versus-log checker); (c) a small real human-labelled dataset with
   published agreement figures. A pattern catalogue alone will not draw contributors, because checklists of "things AI
   does badly" are plentiful.

---

## 10. Product and strategic notes (summary)

- **Unique:** the quality-not-authorship stance with explicit abstention, and provenance-first dataset design.
- **Existing overlap (Verified in this environment, by skill list):** `karpathy-guidelines`, `verification-before-completion`,
  `unslop`, and several `ecc:` verification and review skills. External detectors and prose linters exist; I did not
  survey them and make no claim about their quality.
- **Strongest first use case (Opinion):** honest completion reports and citation integrity, because they are checkable.
- **Feasible for one maintainer:** the skill, the evals, one deterministic checker, a small annotated batch. Not feasible:
  multimodal detection, a multi-domain classifier, a community platform.

## 11. Is the project producing AI slop itself?

Partly, and the documents say so in places. Against the project's own standards:

| Test | Finding |
|---|---|
| Unsupported claims | Rare. Statuses are mostly accurate. Exceptions: `SKILL.md:7` metadata, `PATTERNS.md:5` script name. |
| Fake completeness | Moderate. 15 categories and a coverage matrix look broad; every detection cell is `none`. Honest, but breadth is shown where depth is absent. |
| Documentation of nonexistent functionality | Yes: `DETECTION-ENGINE.md`, `COMMUNITY-LAB-ARCHITECTURE.md`, dataset tracks for code/UI/media. Each is labelled as design. |
| Tests that create false confidence | Mild. 129 green tests prove the tooling is consistent, not that the skill or classifier is useful. The README's "work and are tested" refers to tools, and could be read more broadly. |
| Generated examples adding no value | The 42 synthetic records are useful as fixtures and guide examples; harmful if mistaken for data. |
| Padding and repetition | Yes, across overlapping status and audit documents. |
| Code quality | Not slop. The Python is clean and purposeful. |

---

## 12. Independent verification log

Environment: Windows 11, Python 3.14.6; GitHub Actions uses 3.12.

| # | Command | Actual result | Proves | Does not prove |
|---|---|---|---|---|
| 1 | `python -m pytest -q` | `129 passed, 1 skipped` (skip: `jsonschema` not installed locally) | Tooling is internally consistent; tests run | Skill effectiveness, dataset quality, model value |
| 2 | `python tools/dataset/validate_dataset.py data/processed/aislop-text-v0.1.jsonl --splits-dir data/splits` | `42 records; 0 critical, 0 warnings -> PASS` | File matches schema, no duplicate or leakage across splits | Labels are correct; the data is representative |
| 3 | `python tools/dataset/build_splits.py ... --verify` | `splits match manifest` | Splits unchanged since built | Split quality |
| 4 | `python tools/skill/validate_skill.py skills/anti-ai-slop` | `0 error(s), 0 warning(s) -> PASS` | Skill file format rules | That the skill improves output (project's own docs agree) |
| 5 | `python tools/kb/kb.py validate`, `kb.py render --check`, `render_taxonomy.py --check` | 50 patterns, 15 categories, 0 errors; generated files current | KB schema and generated docs are in sync | That patterns are accurate or detectable |
| 6 | Python snippet over the JSONL (length, digits, cliché words, label source, group structure) | Numbers in D1 | A shortcut exists in the pilot | That a model would exploit it (no model was trained) |
| 7 | Python snippet over `patterns.json` (references, confidence) | 21/50 cite only `PR`; 16 of those `high` confidence | Evidence grounding gap | That the guidance itself is wrong |
| 8 | arXiv API/abs title lookup for 2509.19163 and 2601.06060; DOI HTTP check for Liang et al. | Titles match S03 and S02; DOI returns 200 | Two sources exist as cited | That the register's summaries of them are correct (abstracts not compared line by line) |
| 9 | `gh run list`, `gh repo view`, `gh issue list` | 5 recent CI runs `success`; 1 star, 0 forks; 5 open good-first-issues | CI is green; no external adoption yet | CI quality (same checks as local) |
| 10 | Notebook JSON load | 21 cells, 11 code cells, 0 stored outputs | Notebook parses; no outputs checked in | That training cells run (not executed, per rules) |
| 11 | Regex secrets scan over `.py/.json/.md/.yml` | One match: a deliberate test fixture string in `tests/test_dataset_tools.py:219` | No obvious committed secret | Absence of all secrets |

**Not run, with reason:**
- `claude plugin eval . --case "aas-*"`: needs the maintainer's own login (the repo's reports say `loggedIn: false`)
  and consumes paid usage. Blocked; I did not use any credentials.
- `claude plugin validate .`: not re-run by this audit. The project reports it passed; **Unverified** here.
- Model training, notebook training cells: forbidden by the audit rules.
- Dependency vulnerability scan: no third-party runtime dependencies in `tools/`; CI pins `pytest` and `jsonschema`.
  No `pip audit` was run. **Unverified.**
