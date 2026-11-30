# Security and privacy

## Reporting

Please do not open a public issue for:

- a secret, credential, or personal data found in the repository or the dataset;
- a vulnerability in the tools (for example unsafe file handling in a script);
- a request to remove your own content or data.

Instead, use GitHub's private vulnerability reporting on this repository (Security tab → "Report a
vulnerability"). If that is unavailable, open an issue saying only that you need a private contact, without
details. We aim to acknowledge within 7 days. This is a volunteer project, so no response time is guaranteed.

## Scope notes

- The tools read local files and write reports. They make no network calls, and the tests check that the skill
  ships no scripts.
- `tools/dataset/validate_dataset.py` scans for common secret and personal-data patterns. It is a basic check,
  not a guarantee. Ambiguous matches need human review.
- The Agent Skill is guidance text. Audit any skill before installing it, including this one: skills can direct
  an agent to use tools.
- Nothing in this project certifies that any software is secure.
