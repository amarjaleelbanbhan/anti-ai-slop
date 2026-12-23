<p align="center"><img src="docs/assets/logo.svg" alt="Anti-AI-Slop logo: a hand-drawn person holding a magnifying glass with a check mark in it" width="160"></p>

# Anti-AI-Slop

Tools and guidance to help people and AI agents produce work that holds up when someone checks it,
uses it, relies on it, and maintains it.

**Status: early, pre-release (plugin and skill 0.3.8).** The data tooling and the two deterministic checkers are tested. The
Agent Skill is format-valid and has been smoke-tested, but there is no proof that it improves agent output. The
dataset is a 42-record synthetic pilot that is **not** suitable for training. No model has been trained. Read
[docs/limitations.md](docs/limitations.md) before relying on anything here; the evaluation results are in
[docs/EVALUATION-REPORT.md](docs/EVALUATION-REPORT.md).

## What "slop" means here

An artifact is potential slop when it presents itself as meeting the standard of its purpose (a README,
a research summary, a status report, a lesson) but materially fails that standard when examined in context.
Every finding must state the standard, what failed, why it matters, and the evidence.

- **This is not AI detection.** AI-assisted work can be excellent, and human work can be slop. AI authorship
  and quality are separate variables, and this project models quality.
- **Patterns are prompts, not proof.** An em dash, the word "delve", a gradient, or a bulleted list proves
  nothing by itself. Detectors misclassify non-native English writing (Liang et al. 2023; see
  [RESEARCH.md](RESEARCH.md)).

## What is in the repository

| Part | Path | State |
|---|---|---|
| Agent Skill (prevention and review) | [`skills/anti-ai-slop/`](skills/anti-ai-slop/SKILL.md) | Local skill format validated. Historical eval of earlier builds (16 cases, clean baseline, one run per arm): no improvement over no plugin, and it loaded in only 5 of 15 cases; see [EVALUATION-REPORT](docs/EVALUATION-REPORT.md) |
| Citation existence checker | [`tools/checks/citations.py`](tools/checks/citations.py) | Checks DOIs, arXiv IDs and URLs against free public services; existence only; tested |
| Evidence-record checker | [`tools/checks/evidence.py`](tools/checks/evidence.py) | Checks that each "verified" claim in a JSON record has a command, exit code 0, and output found in a saved file. It does not judge wording; tested |
| Pattern knowledge base | [`knowledge-base/PATTERNS.md`](knowledge-base/PATTERNS.md) | 81 patterns in 18 pattern categories, mapped to 15 top-level slop categories in [`COVERAGE.md`](knowledge-base/COVERAGE.md). Each pattern states its evidence basis; 19 false-positive controls list features that are never findings on their own. Schema-validated. Detection: none, except citation-existence checks for academic and research work |
| Dataset tag taxonomy | [`TAXONOMY.md`](TAXONOMY.md), `data/schema/taxonomy.json` | 30 text tags, controlled vocabulary |
| Dataset schema and pipeline | `data/schema/`, `tools/dataset/` | Validation, dedupe, group-aware splits, reports; tested |
| Pilot dataset | `data/processed/`, `data/splits/` | 42 synthetic, LLM-drafted, **unreviewed** records |
| Training notebook | [`notebooks/colab_train_text_baseline.ipynb`](notebooks/colab_train_text_baseline.ipynb) | Prepared. Its data gate stops it on the pilot data (confirmed on Colab). The training cells have run only on a fake test fixture |
| Community Lab | [`community-lab/`](community-lab/README.md) | A web app for submitting texts and reviewing them independently (Next.js and Supabase). All 7 planned stages are written and tested in an emulated database. **Not deployed, and never run against a real Supabase project** |
| Academic-writing plugin (separate, Apache-2.0, by the same author) | [`academic-writing-plugin/`](academic-writing-plugin/README.md) | Published with an added `LICENSE` and a one-line README path fix; `claude plugin validate` passes |
| Detection design and output contract | [`docs/DETECTION-ENGINE.md`](docs/DETECTION-ENGINE.md), `tools/model/validate_prediction.py` | Design plus contract validator; no engine yet |

## Research audit

[Four-turn pressure tests](evals/pressure/README.md) cover all 15 domains with paired Codex conversations. The pilot tests explicit skill guidance.

[Research notes](docs/research/README.md) · [PDF](docs/research/Anti-AI-Slop.pdf) · [Editable source](docs/research/Anti-AI-Slop.typ). Archived evaluations concern older builds. The new controls have no live model results.

## Conversation review

[Review a conversation](skills/anti-ai-slop/references/conversation.md) or browse the
[28 conversation patterns](knowledge-base/PATTERNS.md#cnv-001). Each has a synthetic example,
a repair and a boundary case. These are project recommendations for human review.
No conversation detector or measured token savings are claimed.

## Independent judgment in everyday use

When the skill is active, check material assumptions before answering or acting.
A quick calculation may settle a question. A consequential decision may need current
evidence. Preferences and fictional settings usually need no fact-check. Skill
selection still depends on the host. For persistent coverage, put the copyable
instructions in the host's standing instructions.

[Copy the instructions](skills/anti-ai-slop/references/independent-review.md#copyable-instructions)
to check a claim, trace agent reports, look for work that may have closed a gap and compare
existing tools. See the [research and test plan](RESEARCH.md#independent-review).
The new cases are synthetic and have no live model results.

## Quick start

Requires Python 3.10+ and pytest. The tools use only the standard library.

```bash
python -m pytest -q                                   # run the test suite
python tools/dataset/validate_dataset.py data/processed/aislop-text-v0.1.jsonl --splits-dir data/splits
python tools/skill/validate_skill.py skills/anti-ai-slop
python tools/kb/kb.py validate
```

Run the training notebook on Colab: see [docs/colab-training.md](docs/colab-training.md). On today's pilot data it
stops at its data gate by design.

Install the skill: see [docs/installation.md](docs/installation.md). Claude Code reads skills from
`~/.claude/skills/<name>/` (personal) or `.claude/skills/<name>/` (project). This repository is also a
Claude Code plugin (`.claude-plugin/plugin.json`).

For PDFs, slides, and educational visuals, see the [document design standards](skills/anti-ai-slop/references/document-design.md) and [reported design failures](docs/DOCUMENT-DESIGN-EVIDENCE.md). The [install guide](docs/installation.md#install-with-the-skills-cli) covers the skills CLI and Claude Code.

Install from the project's Claude Code marketplace (not Anthropic’s curated listing):

```sh
claude plugin install anti-ai-slop --marketplace amarjaleelbanbhan/anti-ai-slop
```

See [maintainer reports on review burden](docs/REVIEW-BURDEN-EVIDENCE.md) for a separate community example.

## Contributing

Patterns, counterexamples, research, annotated examples, and domain checks are all welcome. Start with
[CONTRIBUTING.md](CONTRIBUTING.md). Dataset contributions need provenance, a license or permission
basis, and they go through human review ([data/ANNOTATION_GUIDE.md](data/ANNOTATION_GUIDE.md)).

## Support the project

Ways to help today:
- Pick a [good first issue](https://github.com/amarjaleelbanbhan/anti-ai-slop/labels/good%20first%20issue).
- Contribute licensed, real-world examples for annotation, or volunteer as an independent annotator. This is the
  project's main bottleneck.
- Run the skill evals (`docs/installation.md`) and share the results in an issue.

**Financial sponsorship is not set up yet.** GitHub Sponsors does not currently pay out in the maintainer's region.
When a sponsorship link exists, it will be added here and as a Sponsor button (`.github/FUNDING.yml`). No funding
link elsewhere is official.

## Project documents

- [docs/TUTORIAL.md](docs/TUTORIAL.md): how to use the skill, the two checkers and the pattern list, with real output.
- [docs/EVALUATION-REPORT.md](docs/EVALUATION-REPORT.md): skill evaluation status and results.
- [knowledge-base/COVERAGE.md](knowledge-base/COVERAGE.md): what exists for each slop category (guidance, patterns, data, detection).
- [docs/MISSING-CATEGORY-ANALYSIS.md](docs/MISSING-CATEGORY-ANALYSIS.md) and [docs/DATASET-TRACKS.md](docs/DATASET-TRACKS.md): scope gaps, and the multi-track data plan.

- [docs/PHASE-1-COMPLETION-REPORT.md](docs/PHASE-1-COMPLETION-REPORT.md): the Phase 1 report of 2026-12-01, a historical snapshot, with its evidence logs.
- [docs/PROJECT-REALITY-AUDIT.md](docs/PROJECT-REALITY-AUDIT.md) and [docs/INDEPENDENT-TECHNICAL-AUDIT.md](docs/INDEPENDENT-TECHNICAL-AUDIT.md): historical audits (2026-11-30).
- [docs/ROADMAP-AND-GAP-ANALYSIS.md](docs/ROADMAP-AND-GAP-ANALYSIS.md): prioritised gaps and the next milestone.
- [docs/INTEGRATION-ARCHITECTURE.md](docs/INTEGRATION-ARCHITECTURE.md): how the components fit, including the separate academic-writing plugin.
- [docs/SKILL-SELF-APPLICATION.md](docs/SKILL-SELF-APPLICATION.md): the skill applied to this project's own documents.
- [RESEARCH.md](RESEARCH.md) and [sources/SOURCES.md](sources/SOURCES.md): evidence base and verification status.

## License

Code and the Agent Skill: Apache-2.0 ([LICENSE](LICENSE)). Dataset and documentation: CC BY 4.0
([LICENSE-DATA.md](LICENSE-DATA.md)). Some local files are excluded from both licenses; see [NOTICE.md](NOTICE.md).
