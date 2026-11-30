# Integration architecture

## Principle
Several small, separately useful components share one vocabulary, rather than one large plugin.
The knowledge base, the skill, and the dataset each deliver value without a model. A model is optional and
domain-specific.

```
                 sources/source-register.csv  (evidence, with verification status)
                              │ cited by
        ┌─────────────────────┼──────────────────────────────┐
        ▼                     ▼                              ▼
knowledge-base/patterns.json  data/schema/taxonomy.json   skills/anti-ai-slop/
(cross-domain patterns,  ───▶ (controlled dataset tags,   (prevention + review guidance,
 IDs like COD-001)  maps to    text track only)            domain references)
        │                     │                              │
        │                     ▼                              │ optional companion
        │            data/ (records, splits)                 ▼
        │                     │                    academic-writing-plugin/  (separate,
        │                     ▼                     read-only, own Apache-2.0 LICENSE)
        │            notebooks/ (gated training)
        │                     │
        └──────────▶ tools/model/validate_prediction.py  (output contract: tags or pattern IDs,
                                                          exact-substring evidence, abstain)
```

## What stays untouched
- `academic-writing-plugin/`, all 45 files. Its integrity is checked by `tests/test_protected_plugin.py`
  against `docs/academic-plugin-baseline.sha256`.
- It is published in this repository as a separate component under its own Apache-2.0 `LICENSE`. Its only changes since the audit are that `LICENSE`, the folder rename, and a one-line install-path fix in its README. It is not imported by, copied into, or required by `skills/anti-ai-slop/`.

## What is referenced or integrated
| From the plugin | Here | How |
|---|---|---|
| Academic prose principles (claim strength, synthesis, stable terms, edit/draft/audit modes, preserving World Englishes) | `skills/anti-ai-slop/references/academic-writing.md` | Paraphrased with credit |
| `[citation needed: …]` and labelled-gap markers | Skill, generate step; `ACA-001` | Same convention, own wording |
| Audit format: quote, pattern, fix, plus signal strength and "not proof" | Skill, review section | Same idea, own wording |
| Eval case layout | `evals/` | Same Claude Code eval format (documented by Anthropic); new cases |
| Vocabulary and em-dash lists, `scan_fingerprints.py` | `ACA-005` as a low-confidence review prompt | Referenced only; never a label or a feature |

If both are installed, an agent writing an academic paper can load `academic-voice` for prose and
`anti-ai-slop` for evidence, verification, and reporting. Where they differ, accuracy and the author's meaning
come first. Both say so.

## What is new
- **Domains beyond academic prose:** code, testing, security, UI/UX, media, data/ML, agents, marketing, workplace,
  and education. These are covered in the knowledge base and in the skill references.
- **Explicit false-positive policy**, with eval cases that check it.
- **Data pipeline:** schema, validation, leakage control, notebook gate.
- **Detection output contract** with exact-quote evidence and abstention.

## How components communicate
They communicate through files and IDs, not code imports:

- Knowledge-base patterns list `dataset_tags` that must exist in `taxonomy.json`, and `references` that must exist
  in the source register. `tools/kb/kb.py` enforces both.
- Dataset records use tags from `taxonomy.json`. `validate_dataset.py` enforces this.
- Detector output uses dataset tags or knowledge-base IDs. `validate_prediction.py` enforces this.
- The skill's references point to knowledge-base IDs in prose. They need no runtime dependency.

## Discovery
- **Agents:** the skill's `description` names the trigger situations. Claude Code lists it and loads it on
  demand, and domain references load only when needed.
- **People:** start from `README.md`, then `knowledge-base/PATTERNS.md` (an index table), `TAXONOMY.md`, and
  `docs/installation.md`.

## Extending
| You want to add | Do this |
|---|---|
| A pattern in any domain | Add it to `knowledge-base/patterns.json` and render (`CONTRIBUTING.md` §1) |
| A dataset tag | Change `taxonomy.json`, regenerate `TAXONOMY.md`; a schema minor version bump |
| Guidance for a new domain | Add `skills/anti-ai-slop/references/<domain>.md` and one link in `SKILL.md` |
| A new modality track (code, UI, media) | A **separate** schema and dataset under `data/<track>/`; do not overload the text schema |
| A detector | Any implementation whose output passes `validate_prediction.py` |
