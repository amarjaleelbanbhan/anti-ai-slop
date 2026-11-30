# Notice: what the licenses cover

| Content | License |
|---|---|
| Code: `tools/`, `tests/`, `notebooks/`, `.github/` | Apache-2.0 (`LICENSE`) |
| Agent Skill: `skills/anti-ai-slop/`, eval cases in `evals/` | Apache-2.0 (`LICENSE`) |
| Dataset and schema: `data/` | CC BY 4.0 (`LICENSE-DATA.md`) |
| Knowledge base and documentation: `knowledge-base/`, `docs/`, `*.md` | CC BY 4.0 (`LICENSE-DATA.md`) |

## Not covered, and not published in this repository

- **`academic-writing-toolkit/`**: a separate Claude Code plugin. Its `plugin.json` lists "Amar Jaleel Banbhan"
  as author, and the maintainer describes it as their teacher's work. It contains no license file, so no
  permission to redistribute it is assumed. It is listed in `.gitignore` and kept local and read-only. This
  project paraphrases some of its principles, with credit, in `skills/anti-ai-slop/references/academic-writing.md`,
  and copies none of its text or code. See `docs/TEACHER-PLUGIN-AUDIT.md`.
- **Local research compilations** (`AI-Slop-Investigation.md`, `gemini reserch.html`, `Ai slop small data.md`): these
  have unknown provenance and contain third-party material. They were used only as leads and are excluded from
  publication.

## Third-party sources

Research works are cited, not copied. Their licenses and verification status are listed in
`sources/source-register.csv`.
