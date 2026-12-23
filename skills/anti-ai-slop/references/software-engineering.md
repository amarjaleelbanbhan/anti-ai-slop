# Software engineering and code

Applies to writing, changing, and reviewing code, repositories, and documentation about code.

## Contents
- Working rules
- Failure patterns to check
- Scope and architecture
- Do not flag these

For substantial new functionality, check reuse and fit before designing it.

## Working rules
- Read the existing code and conventions before editing. Follow the architecture unless you can name a concrete reason not to.
- Prefer the smallest change that meets the requirement. No speculative layers, factories, managers, or wrappers.
- Verify that every import, API, flag, and package you use exists in the version the project uses. Look it up; do not recall it.
- Run the code and the relevant tests. Report the command and the actual result.
- Do not hide missing work: mark stubs, TODOs, mocks, and hardcoded values as such. Never present them as a finished feature.

## Failure patterns to check
- Placeholder functions, TODO-only features, mocked responses or hardcoded results presented as real.
- Empty catch blocks, swallowed exceptions, fake error handling, missing error paths.
- Hallucinated imports, methods, flags, or package names.
- Unneeded dependencies for trivial functionality.
- Dead code, duplicate helpers, copy-pasted logic, unreachable branches.
- Hardcoded secrets, URLs, or environment assumptions.
- Comments that restate the code, stale comments, or prompt residue left in files.
- Broad refactors unrelated to the request.
- Unbounded queries, N+1 access, avoidable re-rendering.
- Unsafe parsing, file access, shell execution, or deserialisation.
- README or docs claiming behaviour the code does not have.
- Code that compiles but does not satisfy the requirement.

## Scope and architecture
- Do not change approved behaviour, public contracts, or unrelated files without saying so and getting agreement.
- List what you changed outside the request, if anything.
- A repository that cannot be built from its documented steps is not finished; try the steps.

## Do not flag these
- A code smell as evidence of AI authorship. Assess the issue itself and record provenance only with evidence.
- A beginner's straightforward code, a small project, or a conventional pattern that works.
- Repetition that is clearer than an abstraction.
