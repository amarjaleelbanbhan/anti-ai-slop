# Notice: what the licenses cover

| Content | License |
|---|---|
| Code: `tools/`, `tests/`, `notebooks/`, `.github/` | Apache-2.0 (`LICENSE`) |
| Agent Skill: `skills/anti-ai-slop/`, eval cases in `evals/` | Apache-2.0 (`LICENSE`) |
| Dataset and schema: `data/` | CC BY 4.0 (`LICENSE-DATA.md`) |
| Knowledge base and documentation: `knowledge-base/`, `docs/`, `*.md` | CC BY 4.0 (`LICENSE-DATA.md`) |
| `academic-writing-plugin/` (separate plugin, all files) | Apache-2.0 (its own `academic-writing-plugin/LICENSE`) |

## The separate academic-writing plugin

`academic-writing-plugin/` is a separate Claude Code plugin by Amar Jaleel Banbhan, this project's maintainer. It was
licensed under Apache-2.0 by its author on 2026-11-30 and is published here with only its added `LICENSE` and a one-line install-path fix in its README. It
remains an independent component: `skills/anti-ai-slop/` does not depend on it. See `docs/ACADEMIC-PLUGIN-AUDIT.md`.

## Not covered, and not published in this repository

- **Local research compilations** (`AI-Slop-Investigation.md`, `gemini reserch.html`, `Ai slop small data.md`): these
  have unknown provenance and contain third-party material. They were used only as leads and are excluded from
  publication.

## Third-party sources

Research works are cited, not copied. Their licenses and verification status are listed in
`sources/source-register.csv`.
