# Reported review failures: moving verification to volunteers

This note records project-maintainer accounts, not prevalence estimates or evidence of authorship. It supports the [open-source contribution checklist](../skills/anti-ai-slop/references/open-source-contributions.md), not a new detector or category.

- **Ghostty:** Its [AI policy](https://github.com/ghostty-org/ghostty/blob/main/AI_POLICY.md) describes the cost of making maintainers validate low-effort submissions. It allows qualifying AI-assisted text or code under project-specific rules; do not interpret its policy as a ban on every AI-assisted artifact.
- **Rust:** A [Rust Leadership Council discussion](https://github.com/rust-lang/leadership-council/issues/273) documents maintainers' reported review and moderation load in `rust-lang/rust` and explains the mismatch between producing a submission and checking it. A policy discussion is not a measurement of all Rust projects or a substitute for current repository rules.

**Check before sending:** For a PR changing visible behavior, name one failing-before and passing-after observation, identify exactly what was checked, and say which checks the maintainer would still have to perform. If the claim cannot be checked, mark it unverified rather than asking the maintainer to validate a polished narrative. Always read the repository's actual contribution and disclosure rules.

**Counterexample:** A concise, human-reviewed and permitted AI-assisted change with concrete evidence does not fail this check. Neither does a legitimate docs-only change because it lacks a runtime repro; a checked link or a verifiable source may be the right evidence.
