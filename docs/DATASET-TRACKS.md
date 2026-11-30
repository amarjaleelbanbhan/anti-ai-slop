# Dataset architecture: separate tracks

**Status:**
- Only the **text** track exists: schema 0.2.0, validator, and a 42-record synthetic pilot that is not training-ready.
- Every other track below is a **proposal**, with no schema file, no data and no tooling.
- No track has a detector.

Different kinds of work fail in different ways, so one classifier over everything would learn shortcuts and give
confident answers about things it cannot see. Each track gets its own schema, annotation method, and evaluation.
A track counts as "supported" only when it has licensed data, human annotation with measured agreement, a working
system, and a held-out evaluation.

## Shared record envelope (all tracks)
Every track reuses the fields that are already validated in the text schema:

- `id`, `schema_version`, `track`, `domain`, `language` (where relevant);
- `origin` {label, evidence}, which stays separate from quality;
- `source` {type, url, title, creator, license, permission_basis, collected_at}, required, and missing rights block release;
- `labels` {overall, severity, issue_tags (multi-label, from the knowledge base or the track taxonomy), rationale,
  evidence[], suggested_fix};
- `annotation` {label_source, annotator_count, adjudication_status, confidence, individual_labels[], disagreement};
- `dataset` {split, synthetic_example, leakage_group, near_duplicate_group, dataset_version}.

What changes per track is the **artifact** stored and the **evidence locator** that points into it.

## Tracks

| Track | Artifact stored | Evidence locator | Required context | Status |
|---|---|---|---|---|
| Text and writing | UTF-8 text in the record | Character offsets (validated) | Task, audience, genre | Pilot only |
| Academic and research | Text, plus a list of cited works | Character offsets, plus per-citation check results (resolved / not found / does not support) | The cited sources, or their identifiers | Proposed |
| Software and code | Pointer to a repository at a commit, plus the diff | File, line range and commit; tool findings (test, lint, static analysis) with their output | Requirement or issue, test results, dependency manifest | Proposed |
| UI/UX and design | Screenshots plus a build or URL, and a task script | Screen, element selector and interaction step | User task, device or viewport, accessibility results | Proposed |
| Image and graphics | Image file by stable ID (not embedded in JSONL) | Bounding box or region, plus description | Declared purpose and claimed provenance | Proposed |
| Video and animation | Video file by stable ID | Timestamp range (and region) | Declared purpose, claimed provenance, captions | Proposed |
| Audio, voice, music | Audio file by stable ID | Timestamp range | Declared purpose, consent or licensing for voices | Proposed |
| Agent and automation | Full trace: prompts, tool calls, tool outputs, final report | Step index or tool-call ID, plus the quoted claim | User request, tool permissions, environment | Proposed |

Binary media is never stored inside JSONL. It is referenced by ID and hash, and kept in storage whose license allows
redistribution, or as pointers only when it does not.

## Annotation method per track
| Track | Annotators | Method notes |
|---|---|---|
| Text | Two independent people fluent in the language and familiar with the genre | Existing guide: `data/ANNOTATION_GUIDE.md` |
| Academic | Two annotators with subject knowledge; citation checks done with tools and recorded | Label "unverified" when a source cannot be accessed; never guess "fabricated" |
| Code | Two developers in that language; tool output attached | Run the tests yourself; labels must cite a line or a tool finding |
| UI/UX | Two annotators, at least one doing a keyboard-only pass; an accessibility checker run | Judge task completion, not visual taste |
| Image / video / audio | Two annotators; provenance checked where possible | Judge against declared intent; label style choices as preferences |
| Agent | Two annotators comparing each claim with the trace | Every "done" claim must map to a tool result |

All tracks follow the same rules:
- disagreement is recorded, never averaged away;
- adjudication follows `data/ANNOTATION_GUIDE.md` §9;
- LLM labels may only be stored as `llm_suggested_unreviewed`.

## Evaluation strategy per track
Common requirements:
- group-aware splits;
- a locked test set;
- macro-F1 and per-class results;
- a confusion matrix;
- calibration;
- abstention coverage;
- false-positive rates on high-quality human and AI-assisted work;
- per-language and per-subgroup results where n ≥ 20.

| Track | Additional requirement | Useful non-ML baseline to beat |
|---|---|---|
| Text | Out-of-source test split | Majority class; a length or readability heuristic |
| Academic | Citation-check accuracy reported separately from prose quality | Deterministic DOI/URL resolution |
| Code | Results split by language and repository; never a claim about security | Test pass/fail plus linters plus static analysis |
| UI/UX | Task completion measured with real interaction | Automated accessibility checker |
| Image / video / audio | False positives on intentional style (surreal, stylised) reported | Provenance metadata (when present) |
| Agent | Claim-to-trace matching precision and recall | Rule: a claimed action has no matching tool call |

The non-ML baselines matter. If a deterministic check already catches a failure, it beats a model for that failure.

## Order of work
1. **Text:** reach the training gate (see `docs/colab-training.md` §6).
2. **Agent** and **academic citation** checks: these are mostly deterministic. They need small human-checked sets,
   not training data.
3. **Code:** collect a dataset of real, permissively licensed repository states with tool output.
4. **UI/UX**, then **media:** only when licensed assets and annotators exist.

No track's status changes in `knowledge-base/categories.json` until its schema, data, and evaluation exist in the
repository.
