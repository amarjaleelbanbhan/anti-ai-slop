# Contributing to other people's projects

Applies to pull requests, bug reports, security reports, and issue comments in projects you do not maintain.

## Rules
- Read and follow the project's contribution and AI-use policy before submitting.
- Reproduce a bug or vulnerability before reporting it. Include the version, exact steps, a proof of concept that
  runs, and the real output. Check that every function and file you cite exists.
- Keep pull requests focused: link an issue, explain why, include tests and their output, and change nothing
  unrelated.
- Be able to explain every line you submit. If you cannot, do not submit it.
- Disclose AI assistance where the project asks.
- Never submit unverified "findings" to bug bounties.

## Failure patterns to check
- Unverified AI-assisted bug or vulnerability reports (knowledge base `OSS-001`).
- Large unreviewed contributions that shift work to maintainers (`OSS-002`).
- Hallucinated APIs or packages (`COD-002`).
- Unrequested refactors (`COD-004`).

## Do not flag these
- Large changes the maintainers asked for or agreed to.
- Verified AI-assisted reports with real reproduction.
