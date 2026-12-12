# AI fingerprints: what to check, and what not to infer

Research reviewed: 2026-12-08. Source IDs refer to [the source register](../sources/source-register.csv).

Anti-AI-Slop checks whether an artifact does its job. It does not decide who or what wrote it. A "fingerprint" can mean three different things:

- **A style tendency:** a feature that occurs more often in a particular corpus of model output. Compare groups under matched conditions; do not use it to label a person or document.
- **A provenance signal:** evidence about origin or handling, such as a verifiable record from a known tool or an intentionally embedded watermark. Record what the evidence covers, which issuer or scheme it relies on, and the uncertainty. Missing provenance is not proof of human authorship; verified provenance is not a quality grade [S38].
- **A review signal:** an observable reason to check whether a passage, claim, or code change meets its purpose. This is the only use of "fingerprint" in the review checklist below.

## Copy this instruction into your AI assistant

Use this when asking an assistant to produce or review work. The wording examples are preferences you
can adapt to your audience and genre.

```text
Apply Anti-AI-Slop to this task. Read this guide and the relevant parts of
knowledge-base/PATTERNS.md if they are available. Then complete the task.

- Write for this reader and decision. Lead with the answer. Use concrete
  names, actions, and evidence. Remove generic openings, praise, filler,
  repeated summaries, fake urgency, forced contrasts, and forced lists
  of three. Use headings and lists only when they help the reader.
- Prefer plain words. Avoid em dashes when a period or comma works.
  Replace stock phrases and buzzwords such as "delve," "leverage,"
  "seamless," and "game-changing" when they do not say anything specific.
  Keep technical terms, exact quotations, and required wording.
- Never invent sources, quotes, numbers, results, decisions, or completed
  actions. Check that a source supports the claim, not just that it exists.
  Say what is unverified or incomplete instead of filling the gap.
- In code, keep the change within scope. Use real APIs and dependencies.
  Do not present placeholders as working, swallow errors, or add tests
  that merely mirror the implementation. Report which checks actually ran.
- Use only the checklist sections relevant to the task. Before delivering,
  fix concrete failures and leave good work alone. Do not infer authorship,
  use a detector score as proof, or rewrite to fool a detector.
```

## Writing tells to remove when they do no work

| Tell | What to do instead |
| --- | --- |
| Generic greeting, introduction, or conclusion | Start with the result or question. End when there is nothing left to say. |
| Stock phrases like "I hope this finds you well," "in today's fast-paced world," and "it's not just X, it's Y" | Give the specific reason for the message or the actual difference between X and Y. |
| Buzzwords and inflated praise: "delve," "leverage," "seamless," "cutting-edge," "unlock," "empower," "elevate," "streamline," "revolutionary," or "transformative" | Name the action or result. Keep a term if it has a precise meaning in context. |
| Abstract claims, vague recommendations, fake enthusiasm or urgency | Name what happened, the evidence, what remains uncertain, and any real deadline. |
| Forced lists of three, repeated parallel sentences, heavy em-dash use, or too many headings, bullets, and emojis | Use a structure that helps the reader follow the content. Keep punctuation or formatting that earns its place. |
| Repeated points, redundant transitions, and summaries that add nothing | Keep the clearest version once. Add detail only if it changes understanding or action. |

## The current Anti-AI-Slop checklist

This inventory includes all 50 patterns in the repository at this revision. Each linked entry gives the
evidence basis, an example, a correction, and limitations. The list is not a claim to cover every possible
AI behavior. A style cue alone is not a failure.

**Writing**

- [WRT-001](../knowledge-base/PATTERNS.md#wrt-001) Generic, swappable content
- [WRT-002](../knowledge-base/PATTERNS.md#wrt-002) Padding and empty framing
- [WRT-003](../knowledge-base/PATTERNS.md#wrt-003) Performative empathy and tone mismatch
- [WRT-004](../knowledge-base/PATTERNS.md#wrt-004) Unreviewed bulk machine translation

**Academic writing**

- [ACA-001](../knowledge-base/PATTERNS.md#aca-001) Fabricated or unverifiable citation
- [ACA-002](../knowledge-base/PATTERNS.md#aca-002) Claim stronger than the evidence
- [ACA-003](../knowledge-base/PATTERNS.md#aca-003) Literature review as a chain of summaries
- [ACA-004](../knowledge-base/PATTERNS.md#aca-004) Vague attribution
- [ACA-005](../knowledge-base/PATTERNS.md#aca-005) Clustered stock vocabulary and phrasing (review prompt only)

**Research**

- [RES-001](../knowledge-base/PATTERNS.md#res-001) Stale or undated information presented as current
- [RES-002](../knowledge-base/PATTERNS.md#res-002) Detector-based statistic presented as fact about quality or authorship
- [RES-003](../knowledge-base/PATTERNS.md#res-003) Nonsense 'fingerprint' phrases and paper-mill text
- [RES-004](../knowledge-base/PATTERNS.md#res-004) Peer review that does not engage with the submission

**Software**

- [COD-001](../knowledge-base/PATTERNS.md#cod-001) Placeholder presented as a working feature
- [COD-002](../knowledge-base/PATTERNS.md#cod-002) Hallucinated API, flag or package
- [COD-003](../knowledge-base/PATTERNS.md#cod-003) Swallowed errors and fake error handling
- [COD-004](../knowledge-base/PATTERNS.md#cod-004) Unrequested scope: refactors, abstractions and dependencies

**Testing**

- [TST-001](../knowledge-base/PATTERNS.md#tst-001) Unverified 'tests pass' claim
- [TST-002](../knowledge-base/PATTERNS.md#tst-002) Tests that cannot fail

**Security**

- [SEC-001](../knowledge-base/PATTERNS.md#sec-001) Secrets in code, logs or examples
- [SEC-002](../knowledge-base/PATTERNS.md#sec-002) Authorization only in the front end

**UI and UX**

- [UIX-001](../knowledge-base/PATTERNS.md#uix-001) Controls that do nothing and missing states
- [UIX-002](../knowledge-base/PATTERNS.md#uix-002) Inaccessible interaction
- [UIX-003](../knowledge-base/PATTERNS.md#uix-003) Template layout with no product reason (review prompt)

**Media**

- [MED-001](../knowledge-base/PATTERNS.md#med-001) Synthetic media presented as documentary evidence
- [MED-002](../knowledge-base/PATTERNS.md#med-002) Unintended inconsistency within an image or between frames
- [MED-003](../knowledge-base/PATTERNS.md#med-003) Voice cloning or impersonation without consent

**Agent actions**

- [AGT-001](../knowledge-base/PATTERNS.md#agt-001) Claimed action without tool confirmation
- [AGT-002](../knowledge-base/PATTERNS.md#agt-002) Sycophancy
- [AGT-003](../knowledge-base/PATTERNS.md#agt-003) Following instructions found in untrusted content
- [AGT-004](../knowledge-base/PATTERNS.md#agt-004) Unbounded loops and purposeless tool calls

**Data and ML**

- [DAT-001](../knowledge-base/PATTERNS.md#dat-001) Model-generated labels treated as ground truth
- [DAT-002](../knowledge-base/PATTERNS.md#dat-002) Train/test leakage
- [DAT-003](../knowledge-base/PATTERNS.md#dat-003) Uncurated recursive training on generated data

**Marketing**

- [MKT-001](../knowledge-base/PATTERNS.md#mkt-001) Fabricated social proof
- [MKT-002](../knowledge-base/PATTERNS.md#mkt-002) Fabricated market research or projections

**Work records**

- [WRK-001](../knowledge-base/PATTERNS.md#wrk-001) Invented decisions, owners or results in work records
- [WRK-002](../knowledge-base/PATTERNS.md#wrk-002) Plan without owners, dates, risks or acceptance criteria
- [WRK-003](../knowledge-base/PATTERNS.md#wrk-003) Deliverable that shifts the real work to the recipient

**Education**

- [EDU-001](../knowledge-base/PATTERNS.md#edu-001) Wrong or ambiguous answer key
- [EDU-002](../knowledge-base/PATTERNS.md#edu-002) Submitted work the author cannot explain

**Documentation**

- [DOC-001](../knowledge-base/PATTERNS.md#doc-001) Documentation describes behaviour the code does not have
- [DOC-002](../knowledge-base/PATTERNS.md#doc-002) Unsupported performance or benchmark claim

**Open source**

- [OSS-001](../knowledge-base/PATTERNS.md#oss-001) Unverified AI-assisted bug or vulnerability report
- [OSS-002](../knowledge-base/PATTERNS.md#oss-002) Unreviewed contribution that shifts review work to maintainers

**High-stakes advice**

- [HSK-001](../knowledge-base/PATTERNS.md#hsk-001) Fabricated legal authority
- [HSK-002](../knowledge-base/PATTERNS.md#hsk-002) Deployed assistant contradicts the organisation's own policy
- [HSK-003](../knowledge-base/PATTERNS.md#hsk-003) Directive high-stakes advice without limits

**Social and community content**

- [SOC-001](../knowledge-base/PATTERNS.md#soc-001) Synthetic engagement bait funnelling to spam or scams
- [SOC-002](../knowledge-base/PATTERNS.md#soc-002) Unreviewed LLM text in collaborative knowledge bases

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

The [writing checklist](../skills/anti-ai-slop/references/writing.md#review-checklist) adapts the
reusable-review idea from [Max | AI Everyday's reel](https://www.instagram.com/reel/Dg07Tf7uoBH/)
(reviewed 2026-12-12). The reel's source, [Wikipedia's editor guide](https://en.wikipedia.org/wiki/Wikipedia:Signs_of_AI_writing),
describes observations from one editing community. It can suggest where to look, but cannot validate
a finding or establish who wrote the text. The bundled checklist needs neither link to run.


1. Record the artifact and intended standard. Point to the exact passage, source, failing case, or diff.
2. Separate the observation from the inference. A pattern can prompt review; record a quality finding only when there is a material failure and evidence. If evidence is missing, mark it unverified.
3. Suggest the smallest correction that restores the artifact's purpose. Do not rewrite merely to sound less like a model.
4. Keep any known origin separate from the quality label. Do not turn model names, wordlists, punctuation counts, watermark absence, or detector scores into a quality or authorship label.

A future evaluation should compare reviewers with and without the checklist on genre-matched artifacts with independent quality annotations. Include polished but unsupported prose, strong AI-assisted work, and good human writing that contains the supposed tells. Blind origin during quality review. Report agreement and false positives by genre, and by language background only where such metadata is consented and adequately sampled. Measure whether reviewers find more verified failures, not whether they can guess the writer. This is an evaluation proposal, not a result; the project has not tested the checklist.
