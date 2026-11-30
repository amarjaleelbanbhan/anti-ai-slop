# Technical documentation, changelogs and status reports

Applies to READMEs, API references, install guides, changelogs, runbooks, release notes, and project status reports.

## Rules
- Document only behaviour that exists in the current version. Mark planned features as planned.
- Every command, flag, endpoint, and example must be run against the version you document. If you could not run
  it, say "untested".
- Performance, accuracy, or scalability claims need the method, data, version, and conditions, or they are cut.
  While drafting, use markers such as `[metric needed: …]`.
- Install instructions list real prerequisites and versions, and say what you tested them on.
- A changelog describes what changed in that release, nothing more.
- Status reports separate verified, partly tested, untested, and blocked work (see `SKILL.md`).
- Date anything that changes (versions, prices, support status).

## Failure patterns to check
- Features, flags, or endpoints that do not exist (knowledge base `DOC-001`).
- Benchmarks or performance claims with no method (`DOC-002`).
- Examples whose output differs from what the code prints.
- Outdated steps that fail on the current version.
- Missing operational detail: configuration, limits, error handling, rollback.
- "All tests pass" or "production-ready" without evidence (`TST-001`).

## Do not flag these
- Short documentation for a small tool.
- Formal or terse reference style.
- Docs for an unreleased version that are clearly labelled as such.
