# AI fingerprints: what to check, and what not to infer

Research reviewed: 2026-12-08. Source IDs refer to [the source register](../sources/source-register.csv).

Anti-AI-Slop checks whether an artifact does its job. It does not decide who or what wrote it. A "fingerprint" can mean three different things:

- **A style tendency:** a feature that occurs more often in a particular corpus of model output. Compare groups under matched conditions; do not use it to label a person or document.
- **A provenance signal:** evidence about origin or handling, such as a verifiable record from a known tool or an intentionally embedded watermark. Record what the evidence covers, which issuer or scheme it relies on, and the uncertainty. Missing provenance is not proof of human authorship; verified provenance is not a quality grade [S38].
- **A review signal:** an observable reason to check whether a passage, claim, or code change meets its purpose. This is the only use of "fingerprint" in the review checklist below.

## What the studies support

| Evidence | Result | Boundary |
| --- | --- | --- |
| Reinhart et al. [S35] | Some instruction-tuned models used more participial clauses, nominalizations, and certain coordination structures than the matched human texts. Rates varied by model and genre. | A useful register comparison, not a rule for individual sentences. Dense noun phrases, passive voice, and repeated parallel structures can be appropriate. |
| Kobak et al. [S36] | Across more than 15 million PubMed abstracts, changes in excess vocabulary suggested that at least 13.5% of the 2024 abstracts had been processed with LLMs. | An indirect, corpus-level estimate for biomedical abstracts, not a prevalence estimate for all writing, an individual classifier, or evidence of poor quality. |
| Rallapalli et al. [S37] | In their comparison of 11 LLMs, eight genres, and four decoding strategies, genre had a larger influence on style features than source. | The comparison is bounded by the models, genres, and feature set studied. Use matched baselines, not a universal word list. |
| Liang et al. [S16]; Sadasivan et al. [S39] | Liang et al. found a mean 61.3% false-positive rate on 91 human-written TOEFL essays across seven detectors tested at the time. Sadasivan et al. found detector performance could degrade under text transformations and showed why overlap between human and model text distributions limits separability. | The TOEFL result is not a current or universal error rate. A detector score is not an authorship verdict; it is inappropriate as the sole basis for an accusation, rejection, or grade. |
| Suh et al. [S40] | Existing code-origin detectors performed poorly and generalized inadequately in their benchmark; a trained alternative improved its benchmark result. | A better benchmark score does not validate attribution in mixed human/AI changes or a new repository. A code-origin detector does not establish correctness, test quality, or fitness for a task. |

See [the evidence policy](../RESEARCH.md#2-why-authorship-is-not-the-target) and [existing patterns and false-positive controls](../knowledge-base/PATTERNS.md). Source IDs identify observations, not mandatory rules.

## Review the failure, not the tell

| What prompts a closer look | What to verify before recording a finding | When to leave it alone |
| --- | --- | --- |
| Repeated balanced lists, em dashes, contrast formulas, abstract nouns, or polished transitions | Does the structure hide missing information, repeat the same point, or imply an unsupported causal link? Name the missing decision, evidence, or instruction. | The format fits the genre and the reader can use it. Never flag the punctuation, word, or template by itself. |
| Vague summary, praise, or jargon | Can a reader tell what happened, where, and what to do next? Check the underlying task, not word frequency. | The document is an overview and links to the needed details; short prose need not repeat them. |
| Precise statistic, quotation, or confident citation | Check reference existence and metadata first, then whether the source actually supports the exact claim, population, and date [S06]. | The source supports the statement and the wording preserves uncertainty. Citation existence alone still proves nothing about support. |
| Extra abstraction, a new dependency, boilerplate guards, or tests that mirror the implementation | Compare the diff to the requested behavior and repo conventions. Inspect the dependency and test a relevant failure case. Record concrete scope drift, incorrect behavior, or a test that passes when the intended behavior breaks. | The abstraction supports an actual reuse case, the dependency is justified, or the defensive check protects a documented boundary. |

**Synthetic examples**

- Status report: "The integration is production-ready" is a finding if the cited run covered only local mocks. Better: "The mock test passed. The live API and retry path remain untested." The defect was an unsupported readiness claim, not a writing style.
- Review: A pagination fix adds a new configuration system and tests only that its configuration object exists. Flag scope expansion and the missing pagination regression test. A similarly long diff is not a finding if the requested fix genuinely spans more than one component.
- Counterexample: "Not a backup, a replica" can be exactly the distinction a developer needs at a recovery step. Do not penalize contrast phrasing when it clarifies a decision.

## How to use this in Anti-AI-Slop

1. Record the artifact and intended standard. Point to the exact passage, source, failing case, or diff.
2. Separate the observation from the inference. A pattern can prompt review; record a quality finding only when there is a material failure and evidence. If evidence is missing, mark it unverified.
3. Suggest the smallest correction that restores the artifact's purpose. Do not rewrite merely to sound less like a model.
4. Keep any known origin separate from the quality label. Do not turn model names, wordlists, punctuation counts, watermark absence, or detector scores into a quality or authorship label.

A future evaluation should compare reviewers with and without the checklist on genre-matched artifacts with independent quality annotations. Include polished but unsupported prose, strong AI-assisted work, and good human writing that contains the supposed tells. Blind origin during quality review. Report agreement and false positives by genre, and by language background only where such metadata is consented and adequately sampled. Measure whether reviewers find more verified failures, not whether they can guess the writer. This is an evaluation proposal, not a result; the project has not tested the checklist.
