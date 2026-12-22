# Reproducing the paired audit

Base 863982c. The archived scores describe older builds. No new behaviour measurements were made.

    python tools/skill/audit_pairs.py evals/reports/2026-12-01-official/runs1.json evals/reports/2026-12-01-official/runs1-v032.json > audit.json
    python tools/skill/contrast.py > prompts.jsonl
    python tools/skill/contrast.py --grade responses.jsonl

The audit reads completed, balanced exports with one scored rubric. It counts whitespace fields in grader evidence, including markup. It sums costUsd, ignoring the separate judgeCostUsd field. Preserve the distinction between no trigger grader and a failed trigger. Compare fingerprints before pooling. For repeat trials the index is descriptive only. Do not infer matched randomness. The exports declare three runs even when fewer were observed. Verify expected counts against the invocation before accepting new data. The recorded plugin version is separate from the skill version.

The contrast generator emits 30 synthetic development probes. Pass only the prompt to a model in a fresh session. Collect one JSON object per line with id and reply per condition, model and repetition. Use separate files. Keep original responses and timeouts. Missing rows cause rejection, never drop them silently. The scorer ignores case and surrounding whitespace. No LLM judge is needed. These are public development examples, unsuitable as a hidden test set.

For prospective studies archive commit, plugin and skill hashes, runner, model snapshot, decoding settings, actual loaded files, prompts, raw traces, rubric, requested repeats, failures, usage and timing. Keep sensitive traces private. Report automatic loading separately from forced delivery. The archived single-case README score changes both disappear if that case is excluded. This sensitivity check must accompany the unmodified results.
