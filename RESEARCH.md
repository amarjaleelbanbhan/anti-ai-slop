# Research base

What the project's position rests on. Each claim below names its source ID from
`sources/source-register.csv`, where the verification status and limitations are recorded. Claims are labelled:

- **[Research]:** a finding from a study;
- **[Doc]:** official documentation;
- **[Opinion]:** a perspective or comment piece;
- **[Secondary]:** an unverified lead;
- **[Project]:** a project recommendation.

Research snapshot: 2026-11-30; fingerprint and detector evidence updated 2026-12-08.

## 1. What slop is
- **[Opinion, S01]** A 2026 Comment in *Nature Human Behaviour* argues that "slop" is partly a social judgement:
  what a community recognises as unwanted AI content. It also argues that detection alone will not remove it.
  The page was behind a login, so its argument was confirmed from search results only.
- **[Opinion, S02]** Kommers et al. (ACM AI Letters, 2026) describe family-resemblance features of prototypical
  slop: superficial competence, asymmetric effort, and mass producibility. They also argue that slop has social
  and aesthetic functions worth studying. This was verified from the arXiv version.
- **[Research, preprint, S03]** Shaib et al. built an expert-derived set of interpretable dimensions for text
  slop. They found binary slop judgements somewhat subjective but correlated with dimensions such as coherence
  and relevance, and conclude that automated measurement remains open.
- **Unverified definitions.** The philosophical "explication" paper (S04) and the biomedical-video definition
  (S05) could not be opened. They are cited in the project brief and are listed as unverified.
- **[Project]** Working rule: an artifact is potential slop when it presents itself as meeting its purpose's
  standard but materially fails it in context. Record the failure and the evidence, and never infer failure from
  authorship or style. This combines S02's "superficial competence" with genre adequacy. It is a working
  framework, not a settled definition.

## 2. Why authorship is not the target
- **[Research, S16]** Liang et al. (2023) found that seven tested GPT detectors averaged a 61.3% false-positive
  rate on 91 human-written TOEFL essays. This is a result for that sample and those tools, not a current or
  universal detector error rate.
- **[Research, S17]** Weber-Wulff et al. (2023) tested 14 detection tools and found all below 80% accuracy and
  weak on edited or paraphrased AI text. This is from search results quoting the publisher page.
- **[Research, S09]** Pew's 2026 analysis of about 490,000 pages used a detector to estimate population-level AI
  use. It reports more em dashes and some "AI-favoured" words, and states that no single marker proves AI
  authorship. These are population trends and say nothing about one document. Figures come from search results;
  the page was not opened.
- **[Project]** Consequence: the dataset keeps `origin` separate from the quality label. Training never uses
  origin. Word, punctuation, and design-trend lists are review prompts, never labels or features.

- **[Research, S35–S40; Project]** See [AI fingerprints](docs/AI-FINGERPRINTS.md) for evidence on style,
  provenance and code-origin detection, with practical review checks and false-positive controls.

## 3. Communities differ
- **[Research, S14]** Lloyd et al. (CHI 2025) analysed rules in more than 300,000 subreddits. AI rules are most
  common in art and celebrity communities and in larger subreddits, and they range from bans to disclosure
  requirements. This is from search results; the full text was not read.
- **[Project]** Consequence: community opinions are recorded with their community, platform, and date, and the
  skill tells agents to follow the rules of the place they contribute to.

## 4. Code quality evidence
- **[Research, preprint, S07]** Liu et al. studied about 302,600 AI-attributed commits. Static analysis found
  issues, 89.3% of them code smells, and 22.7% of tracked issues persisted to the latest revision. These are
  static-analysis findings, not runtime defects.
- **[Research, preprint, S08]** Tufano et al. built a taxonomy of 87 developer-attributed quality issue types in
  AI-generated code, from commits, conversations, and interviews. The arXiv page says the paper was accepted for
  ICSE 2027. The full taxonomy is not yet read, so mapping it to `knowledge-base/` is open work.
- **[Project]** Consequence: code is a separate track that needs repository context, tests, and tool output. A
  text classifier must not judge code.

## 5. Platform and tooling documentation
- **[Doc, S11, S12, S13]** Anthropic's Agent Skills documentation defines the `SKILL.md` format (name and
  description limits, progressive disclosure, a body under 500 lines, references one level deep) and the Claude
  Code install paths. `tools/skill/validate_skill.py` implements these rules.
- **[Doc, S10]** Hugging Face split file naming (`train`, `validation`, `test`) is followed in `data/splits/`.

## 6. Leads not yet verified
These are **[Secondary]** and were not used as evidence:

- **S19** (local investigation report), **S20** (Gemini export), and **S21** (pasted notes). They list incidents
  and prevalence figures: curl ending its bug bounty, legal hallucination trackers, Graphite, Kapwing, Deezer,
  NewsGuard, Originality.ai, and fabricated citations at AI conferences.
- S20 contains at least one misattribution: it credits Kommers et al. to Taylor & Francis.
- Each figure must be checked at its primary source before it enters `knowledge-base/` or the docs.

## 7. Existing datasets reviewed
- **S15** `Dorman11/slop-classification-bucket` (MIT card). It holds human slider votes with disagreement kept,
  and its card says the labels are not quality or AI-generatedness. It was **excluded** because its upstream text
  sources are unnamed, so redistribution rights cannot be established.

## Open research tasks
1. Open S01, S04, and S05 at the publisher and confirm their metadata and claims.
2. Read the S08 taxonomy and map it to the `COD-`/`TST-` patterns.
3. Verify the prevalence and incident leads in S19 and S20 that the project wants to cite.
4. Find licensed, human-written and human-labelled text with quality annotations, for the dataset.
