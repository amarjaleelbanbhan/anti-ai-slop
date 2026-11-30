# Contributing

Thank you for helping. This project values verified usefulness over volume: one well-evidenced pattern or
one carefully annotated real example is worth more than a hundred generated ones.

## Ground rules

- Criticise artifacts and practices, never people or groups. Do not submit material that targets an individual creator.
- Do not submit personal data, private messages, secrets, or copyrighted text without a valid basis.
- Mark synthetic examples as synthetic. Never present them as real community observations.
- Attribute community opinions and give their context (community, platform, date). One comment is not a universal rule.
- Disagreement and counterexamples are welcome. Changes to labels and the taxonomy are recorded in `CHANGELOG.md`.

## Setup and checks

```bash
python -m pytest -q
python tools/dataset/validate_dataset.py data/processed/aislop-text-v0.1.jsonl --splits-dir data/splits
python tools/skill/validate_skill.py skills/anti-ai-slop
python tools/kb/kb.py validate
python tools/kb/kb.py render --check
python tools/dataset/render_taxonomy.py --check
```

All of these must pass before a pull request is merged. CI runs them (`.github/workflows/ci.yml`).

## What you can contribute

### 1. A pattern (knowledge base)
Edit `knowledge-base/patterns.json`, then run `python tools/kb/kb.py render`. Every field is required:

- `id`: the category prefix plus the next number (for example `COD-005`).
- Category and subcategory, name, and description.
- Symptoms, why it matters, and a poor and an improved example (mark both as synthetic unless you have permission to quote).
- Detection, correction, severity, domains, dataset tags (may be empty), references (source IDs, or `PR` for a project recommendation), confidence, and limitations.

A pattern must describe an observable failure relative to a purpose. Style preferences belong in `limitations`
as false-positive risks, not as patterns. Use the **New pattern** issue template to discuss a pattern first.

### 2. A research source
Add a row to `sources/source-register.csv` with what you actually verified, and how. If you could not open the
primary source, say so in `verification`. Preprints, opinion pieces, vendor reports, and community anecdotes
must be labelled as such.

### 3. A dataset record
Read `data/ANNOTATION_GUIDE.md` and `data/DATASET_CARD.md` first. Use the **Dataset record** issue template.
A record needs:

- domain, context, task, observed issue, evidence, proposed tag, and a counterexample if you have one;
- source URL or description, license, and permission basis. Missing rights information blocks inclusion;
- confirmation that it contains no personal data or secrets.

Maintainers add records through human annotation. Labels from an LLM may be stored only as
`llm_suggested_unreviewed`.

### 4. A dataset tag
Changing `data/schema/taxonomy.json` affects the schema. Open an issue first. A new tag needs a definition,
an observable signal, a counterexample, and a verification method, and `TAXONOMY.md` must be regenerated.

### 5. Skill improvements
Keep `SKILL.md` short and put domain detail in `references/`. Add or update an eval case in `evals/` that would
fail without your change. Run `python tools/skill/validate_skill.py skills/anti-ai-slop` and, if you have
Claude Code logged in, `claude plugin eval . --case "aas-*" --runs 1`. Report the result in the pull request.

## Corrections and removal

To correct a label or remove a record (for example, if you are the author of quoted material), open an issue
with the **Removal or correction request** template, or follow `SECURITY.md` for anything private. Removals are
applied in the next dataset release and noted in `CHANGELOG.md` without repeating the removed content.

## Versioning and releases

- `data/schema/record.schema.json` follows semantic versioning (`schema_version`). Adding a required field or
  changing an enum is a minor version change before 1.0.
- Dataset releases are tagged `data-vX.Y.Z`. Each record carries `dataset.dataset_version`. Split files and
  `data/splits/MANIFEST.json` are regenerated only for a release, and the test split is never tuned on.
- The skill version is in its `metadata.version`.
- Every release updates `CHANGELOG.md`. Maintainers tag releases only after CI passes.

## Commits

Use conventional prefixes (`feat`, `fix`, `docs`, `test`, `ci`, `chore`, plus a scope such as `skill` or `dataset`).
Keep one logical change per commit. Do not add AI co-author trailers.
