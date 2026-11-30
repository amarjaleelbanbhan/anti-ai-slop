# Audit: `academic-writing-toolkit` (protected component)

Audited 2026-11-30. Every statement below is based on the plugin's own files, quoted or named by path.
Statements marked **Observed** come from running its script on test input outside the folder.
Statements marked **Assessment** are this project's opinion.

## 0. Protection and identity

- **Location:** `academic-writing-plugin/`. It was audited as `academic-writing-toolkit/`, and the folder was renamed at the author's request on 2026-11-30 (`git mv`; no file contents changed). The plugin's own name in `plugin.json` is still `academic-writing-toolkit`.
- **Status:** read-only, at the maintainer's instruction. No existing file inside it was edited, moved, renamed or reformatted. On 2026-11-30 the author asked for three changes, and these are the only ones: add `LICENSE` (Apache-2.0); rename the folder from `academic-writing-toolkit/` (a pure move); and fix the install path in `README.md` to the new folder name (one line).
- **Proof of non-modification:** SHA-256 hashes of the 45 original files, taken before this audit, are in `docs/academic-plugin-baseline.sha256`. It now holds 46 entries: the added `LICENSE`, the edited `README.md`, and 44 files whose hashes have not changed since the audit. `tests/test_protected_plugin.py` re-hashes the folder and fails if any file changed, was added, or was removed.
- **Author:** Amar Jaleel Banbhan, the maintainer of this project. This is stated in `.claude-plugin/plugin.json` and was confirmed by the maintainer on 2026-11-30. An earlier task description called it a teacher's work; that was corrected.
- **Git:** the folder is not a Git repository, so there is no history to preserve or inspect.
- **Version:** `1.0.0` (`plugin.json`).

## 1. What the plugin does

Its `README.md` and `plugin.json` describe two skills for academic and technical English:

- **`academic-voice`**: writes and edits academic prose so it has "a real argument, a visible stance and honest evidence" (`README.md`).
- **`no-ai-fingerprints`**: drafts, edits or audits text "so it has none of the observable AI-writing fingerprints" (`README.md`). It includes a scanner script and five eval cases.

The README states that "Neither one fabricates sources or plants deliberate errors, and neither claims to guarantee any AI-detector result."

## 2. Target users and use cases

Taken from the skill descriptions:

- **Users:** academic authors and EFL writers (`plugin.json` keywords: "academic writing", "EFL"), and teachers auditing student work. One eval prompt says "one of my BS students".
- **Texts covered:** journal articles, abstracts, literature reviews, proposals, chapters, theses, methods and discussion sections, reviewer responses, cover letters, statements of purpose, grant text, teaching materials (`academic-voice/SKILL.md`), plus READMEs and technical documentation (`no-ai-fingerprints/SKILL.md`).
- **Trigger phrases:** "make this sound less like AI", "humanise", "remove AI tells", "sounds like ChatGPT", "clean this up", and requests to audit a draft.

## 3. Feature inventory (complete)

| Component | Path | What it is |
|---|---|---|
| Plugin manifest | `.claude-plugin/plugin.json` | Name, version, description, author, keywords |
| README | `README.md` | Skill summary, install command `claude plugin install ./academic-writing-toolkit` at audit time (updated to `./academic-writing-plugin` after the folder rename, at the author's request), test command `claude plugin eval` |
| Skill: academic-voice | `skills/academic-voice/SKILL.md` (106 lines) | Two modes (edit / draft); conventions (APA 7, British English); rules on openings, rhythm, transitions, hedging, concreteness, paragraph discipline, evidence and claim strength, literature reviews, terminology, authorial position, conclusions; a final-pass checklist; hard limits |
| Skill: no-ai-fingerprints | `skills/no-ai-fingerprints/SKILL.md` (110 lines) | Three modes (draft / edit / audit); rule sections A–H (vocabulary, stock phrases, structure and rhythm, punctuation and formatting, academic content, technical writing, chatbot leftovers, specificity and voice); a counted final check; hard limits |
| Reference | `skills/no-ai-fingerprints/references/pattern-catalogue.md` (124 lines) | Replacement table, technical-term exceptions, stock-phrase table, structural patterns with before/after examples, academic and technical examples, audit output format |
| Script | `skills/no-ai-fingerprints/scripts/scan_fingerprints.py` (141 lines, standard library only) | Counts listed vocabulary, stock-phrase regexes, chatbot and Markdown leftovers, paragraph- and sentence-opening transitions, em dashes against a ~1-per-500-words limit, possible triplets, trailing "-ing" clauses, and sentence-length mean and SD. Text or `--json` output |
| Evals | `skills/no-ai-fingerprints/evals/*` (5 cases, 27 LLM grader files, 1 scaffold script, 1 fixture text) | `audit-flags-chatbot-and-moreover`, `edit-preserves-terms-and-voice`, `no-invented-citations`, `rewrite-pivotal-ai-sentence`, `technical-missing-metrics`. Format: `case.yaml` (schema_version "1.1"), `prompt.md` with front matter, `graders/*.md` (`type: llm`) |

There are no other files. The plugin has no hooks, commands, agents, MCP servers or network calls.

## 4. Writing and editing principles

These are paraphrased from the plugin's files.

- **Accuracy and the author's meaning come first.** "Accuracy always outranks sounding natural" (`academic-voice`). "Accuracy and the author's meaning come before style every time" (`no-ai-fingerprints`).
- **Edit with minimum change.** Preserve the author's terminology, argument, spelling convention and voice. If a change would alter meaning, flag it rather than make it silently. Both skills say this.
- **Keep correct World English usage.** Features of "South Asian and other World Englishes" are kept as correct usage, not flattened.
- **Lead with the point.** No scene-setting openers.
- **Match claim strength to evidence.** Use verbs graded from *suggests* to *establishes*, and do not inflate findings.
- **Hedge only where evidence is thin,** but do not manufacture certainty either.
- **Synthesise literature reviews** around agreements, conflicts and gaps, not as a chain of summaries.
- **Keep terminology stable.** Repeating the right word beats switching synonyms for variety.
- **Take a visible authorial stance** where the genre allows it.
- **Write conclusions that add an analytical consequence,** not a restatement.

## 5. How it identifies and corrects poor AI-generated writing

- **Identification.** A catalogue of surface patterns (sections A–D and G), plus content checks (E: citations, vague attributions, gaps; F: unsupported performance claims, missing procedure details, placeholder data). The scanner gives counts for the surface patterns.
- **Correction.**
  - Replacement table: the best fix is often to cut the word and say the specific thing.
  - Restructuring advice for triplets, trailing clauses, template paragraphs and generic endings.
  - Labelled markers instead of invented content: `[citation needed: <claim>]`, `[dataset size and split]`, `[accuracy/F1 on test set]`.
- **Audit mode.** Quote, name the pattern, suggest a fix. Present findings "as prompts for a closer look, not as proof of AI use". Separate stronger signals (unverifiable references, chatbot leftovers, a change from the writer's earlier work) from weak stylistic ones (`pattern-catalogue.md` section 7).

## 6. Instruction and prompt-engineering techniques

- Mode selection inferred from the request (edit / draft / audit).
- Progressive disclosure: the core rules sit in `SKILL.md`, and the catalogue is read "the first time you use the skill in a conversation".
- Explicit "avoid / try instead" tables and before/after examples.
- A counted final checklist with zero targets.
- Hard-limit sections at the end of each skill.
- Pairing: each skill tells the agent to use the other if present, with a conflict rule (accuracy wins).
- Honesty about detectors: "Detectors are statistical and inconsistent, and they misfire on careful non-native writing".
- Eval-driven testing with LLM graders.

## 7. Supported platforms and compatibility

- Packaged as a Claude Code plugin (`.claude-plugin/plugin.json`). The README gives `claude plugin install` and `claude plugin eval`.
- Each skill uses `SKILL.md` front matter with `name` and `description` only. That matches the portable Agent Skills format (checked against Anthropic's Agent Skills docs, fetched 2026-11-30).
- **Not tested here:** installing the plugin or running its evals.
  - `claude plugin install` was not run.
  - A `claude plugin eval .` run from the project root, meant for this project's own eval suite, also discovered the plugin's `audit-flags-chatbot-and-moreover` case and tried to start it.
  - That attempt failed at authentication (`Not logged in`). Its scaffold script was not run, because `--scaffold` was not passed, and the protected-plugin integrity test still passes afterwards.
  - Later runs use `--case "aas-*"` to exclude the plugin's cases.
  - Compatibility beyond Claude Code is not claimed by the plugin and was not tested.

## 8. Architecture and file structure

One plugin with two independent skills. `no-ai-fingerprints` has a reference file, a script and evals. `academic-voice` is a single `SKILL.md`. The skills cooperate only through instructions ("use it as well"). There is no shared code.

## 9. Dependencies and integrations

- Script: Python standard library only (`json`, `re`, `sys`).
- Evals need Claude Code's plugin eval runner. The scaffold script `place-files.sh` needs bash.
- No external services or network access.

## 10. Limitations and missing capabilities

Each point is **Observed** or **Assessment** as marked.

1. **Observed:** the scanner flags documented technical exceptions. On "We used robust standard errors." it reported `robust ×1`, although `pattern-catalogue.md` section 2 lists "robust standard errors" as legitimate. The script only prints a reminder that technical terms may be legitimate.
2. **Observed:** on a Windows console the multiplication sign in the text output printed as a replacement character. This is cosmetic, and `--json` is unaffected.
3. **Assessment:** rule A ("Don't use these words") and rule D (em-dash limit) are style prescriptions, not evidence of a quality failure. The plugin itself says the lists "date as models change" and that no pattern establishes authorship. Even so, the default action in draft and edit mode is avoidance, which can remove legitimate usage. Our project must not turn these lists into quality labels or classifier features (brief section 3.1 and section 4).
4. **Assessment:** the plugin covers academic and technical prose only. It does not cover code correctness, testing, security, UI/UX, media, data/ML, or agent status reporting.
5. **Assessment:** the evals test instruction-following on five prompts. There is no dataset and no measure of whether outputs are better for readers.
6. **Assessment:** the stated goal includes making text read "like a real researcher wrote it". Our project's goal is quality, not passing as human. The plugin's hard limits (no fake errors, no evasion promises) keep the two goals compatible, but the framing differs and should not be copied.
7. **Observed:** there is no license file. See section 11.

## 11. Licensing and attribution

- At audit time there was no `LICENSE` file, license field or copyright notice in any of the 45 files. On 2026-11-30 the author added Apache-2.0 (`academic-writing-plugin/LICENSE`). `plugin.json` still has no `license` field; adding one is optional and was left to the author.
- `plugin.json` gives the author as "Amar Jaleel Banbhan".
- **Consequence:** the author is this project's maintainer, and the plugin is now Apache-2.0, so it is published in this repository as a separate component. This project:
  - copies no text, tables, code or eval files from the plugin;
  - refers to it by path and paraphrases its principles with attribution;
  - keeps the folder under its own license file (see `NOTICE.md`);
  - publishes it with only the author-requested changes: the added `LICENSE`, the folder rename, and the README install path.

## 12. Reuse classification

| Item | Classification | How |
|---|---|---|
| Whole plugin | **Reference** (use side by side) | Users may install it alongside `anti-ai-slop`. Our skill mentions it as an optional companion for academic prose and does not depend on it |
| Principles in sections 4 and 5 | **Integrate by paraphrase, with attribution** | `skills/anti-ai-slop/references/academic-writing.md` restates the compatible principles in our own words and credits the plugin |
| `[citation needed: …]` and labelled-gap markers | **Integrate (idea)** | Adopted as the convention in our skill. Markers are a common editorial practice, credited here |
| Audit format (quote, pattern, fix, plus signal strength and "not proof") | **Integrate (idea)** | Matches our review format. Credited |
| Eval format (`case.yaml`, `prompt.md`, `graders/*.md`) | **Extend** | Our skill's evals follow the same Claude Code eval format in `evals/anti-ai-slop/`. Only the format is reused; cases are new |
| Vocabulary and phrase lists, em-dash limit | **Do not integrate as rules** | Kept as a review prompt only. Never a finding, label, or model feature (false-positive policy) |
| `scan_fingerprints.py` | **Reference only** | Not copied or imported (no license). Its counts may be shown to a human reviewer as prompts, never as dataset labels |

## 13. What Anti-AI-Slop adds beyond the plugin

- **Wider coverage:** prevention guidance for code, testing, security, UI/UX, data/ML, media, research and agent status reporting (`skills/anti-ai-slop/`).
- **Explicit false-positive policy:** style, punctuation, frameworks and suspected AI origin are never findings by themselves.
- **Data work:** a versioned dataset schema that separates origin from quality. It adds multi-label tags, evidence spans, rights metadata, annotator tracking, a validation and leakage pipeline, and a gated training notebook.
- **Knowledge base:** a cross-domain pattern knowledge base with IDs, severity, evidence and confidence (`knowledge-base/patterns.json`).
- **Detection design:** a design and output contract for a future engine that must abstain and quote exact evidence (`docs/DETECTION-ENGINE.md`).
- **Contribution tooling:** a contribution and governance system.
