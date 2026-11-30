# Testing, verification, security, privacy, reliability

## Contents
- Testing and verification
- Security and privacy
- High-stakes handling

## Testing and verification
Failure patterns:
- Code never executed after it was written.
- Compilation or lint reported as proof of correctness.
- Tests written but not run; tests with no meaningful assertions; tests that restate the implementation.
- Only the happy path covered; no boundary, error, authorisation, state-transition, or recovery cases.
- External services mocked and then reported as verified.
- Database migrations or queries never run against a real database.
- Browser, mobile, accessibility, or end-to-end behaviour not checked where relevant.
- Results that are stale, fabricated, or from a different commit.
- "All tests pass" with no command, output, commit, or environment.

Practice:
- Write the check that would fail if the requirement were not met, see it fail where practical, then make it pass.
- Report: command run, environment, number passed/failed, and what the tests do not cover.
- A passing suite is evidence, not proof. Say which requirements it does and does not exercise.

## Security and privacy
Check, and report as separate explicit risks (never folded into a quality score):
- Hardcoded secrets, credentials, or secrets in logs.
- Authorisation enforced only in the front end.
- Injection, XSS, CSRF, path traversal, unsafe redirects, permissive CORS, unsafe deserialisation.
- Custom cryptography where a vetted library exists; weak password storage (see the base64 case in examples).
- Cross-user or cross-tenant data exposure.
- Missing input validation, rate limits, or resource limits.
- Sensitive data in logs, URLs, telemetry, screenshots, or examples.
- Insecure defaults, debug endpoints, exposed stack traces.
- Vulnerable, abandoned, unnecessary, or unpinned dependencies.
- No backup, restore, or failure-mode plan where one is required.

Recommend tools (tests, linters, dependency audit, static analysis) and expert review. Do not say they
were run unless you ran them and have the output. Do not certify anything as "secure".

## High-stakes handling
For health, legal, financial, employment, safety, and security guidance: state jurisdiction and date
where relevant, include risks and limits, cite sources you checked, and point to a qualified person.
Never give directive advice on thin context, and never promise guaranteed outcomes.
