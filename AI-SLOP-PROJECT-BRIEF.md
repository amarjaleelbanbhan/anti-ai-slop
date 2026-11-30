# AI Slop: Research Base and Claude Code Project Brief

**Research snapshot:** 30 November 2026  
**Purpose:** Use this document as the starting specification for an open-source, community-maintained Anti-AI-Slop project. Give this entire file to Claude Code from the intended project directory.

---

# PART I — RESEARCH BASE

## 1. Mission and working definition

The project should help people and AI systems recognise low-quality, careless, misleading, generic, unhelpful, or poorly executed work, and help AI agents avoid producing it.

Do **not** define AI slop simply as “content made by AI.” That would incorrectly classify useful AI-assisted work and miss careless human-made work.

Use these complementary lenses:

1. **Community judgment:** What a particular community considers unwanted, intrusive, low-value, misleading, or inappropriate content. A 2026 *Nature Human Behaviour* paper argues that AI slop is best understood partly as a social judgment, not merely a technical property.
2. **Superficial competence:** Work that looks competent at first glance but lacks the substance, craft, accuracy, purpose, or intent expected of that type of work.
3. **Care and accountability:** Whether someone took responsibility for checking accuracy, usefulness, context, likely interpretation, and consequences.
4. **Genre-specific adequacy:** An artifact should be judged against the real standard for its purpose. A research paper, software patch, illustration, tutorial, product page, and comedy image do not share the same quality criteria.

A useful provisional rule is:

> Treat an artifact as potential slop when it presents itself as fulfilling a recognizable purpose or quality standard, but materially fails that standard when examined in context. Record the specific failure and evidence. Do not infer failure merely from AI authorship, style, or appearance.

This is a working framework, not a universal scientific definition. Some communities reject AI-generated content because of its provenance even when it is technically competent. Other communities accept AI assistance when it is disclosed, useful, and compliant with their rules. Record these differences rather than pretending there is one universal opinion.

## 2. Core principles

- AI-assisted work can be excellent. Human-made work can be slop.
- AI authorship and quality are separate variables.
- A pattern is a warning sign, not proof. An em dash, gradient, rounded card, list, or particular word does not prove AI use or low quality.
- A visually polished artifact can be functionally broken.
- A long artifact can contain little useful information; a short artifact can be excellent.
- A model should explain observable problems, point to evidence, and abstain when context is missing.
- Context matters: task, audience, domain, community policy, language, cultural setting, medium, stakes, and intended use all affect judgment.
- Do not punish accessibility writing, non-native English, dialects, simple language, unusual art styles, satire, intentionally surreal work, beginner code, or constrained templates merely because they differ from a narrow stylistic preference.
- Never market the model as a reliable detector of whether a person used AI. The model's initial job is quality-risk assessment, not authorship forensics.

## 3. What to recognise: cross-domain taxonomy

The following are candidate patterns for research, annotation, agent guidance, and evaluation. They are not all universal rules. Each pattern must have a definition, a domain, an observable signal, an example, a counterexample, and a way to verify it.

### 3.1 Writing and communication

- Generic language that could fit almost any person, product, or situation.
- Filler paragraphs and low information density.
- Repeating the same point in several sections.
- Empty introductions and conclusions that add no value.
- Unnecessary headings, forced lists, and overly symmetrical structures.
- Unnatural transitions and repetitive sentence templates.
- Corporate jargon, exaggerated enthusiasm, fake empathy, or performative confidence.
- Over-polished but context-insensitive prose.
- Unsupported claims, invented details, and false personalization.
- No concrete examples, evidence, or useful next step when these are required.
- Rephrasing source material without synthesis or attribution.
- A voice that does not fit the author, audience, or communication channel.
- Unnecessary verbosity or needless simplification.
- Tone mismatch: casual language in a formal notice, legalistic language in a friendly message, or fake intimacy in customer support.

Commonly noticed phrases and patterns include “in today's rapidly evolving landscape,” “delve,” “tapestry,” “unlock,” “seamless,” “game-changer,” “it is important to note,” “let's dive in,” “whether you're a beginner or an expert,” “not just X but Y,” and repetitive “moreover/furthermore/in conclusion” transitions. Treat this list as a review prompt only. Never make a word blacklist the classifier's primary logic. These phrases can be appropriate in context.

### 3.2 Research, factuality, and knowledge work

- Fabricated references, authors, titles, dates, journals, URLs, or DOI identifiers.
- Real sources cited for claims they do not support.
- Quotations that cannot be located in the cited source.
- Unsupported statistics or invented benchmark results.
- Confident statements where evidence is weak or unavailable.
- Stale information presented as current.
- Confusing correlation, causation, estimates, and facts.
- Omitting important limitations, counterevidence, uncertainty, or sample context.
- Summaries that do not represent the source accurately.
- Literature reviews generated from abstracts without checking relevant full text.
- Fake experiments, datasets, interviews, participants, or case studies.
- Charts with wrong labels, misleading scales, or numbers that cannot be traced to data.
- Recommendations that ignore the actual question, constraints, or evidence.
- Failure to distinguish source facts from inference and speculation.

### 3.3 Images, illustration, and graphic design

Potential visual or semantic defects:

- Anatomical distortions, fused or extra fingers, impossible joints, inconsistent faces.
- Broken object geometry, perspective, scale, reflections, shadows, or lighting.
- Gibberish text, damaged logos, fake labels, or malformed typography.
- Inconsistent details within one image.
- Unintended repetition, clutter, weak composition, or no focal point.
- Excessive plastic-looking surfaces, generic textures, or synthetic sameness.
- Generic stock-like imagery unrelated to the subject.
- Misleading product images or fabricated documentary evidence.
- Fake historical, news, charity, or disaster imagery presented as real.
- Emotional engagement bait using fabricated people, children, animals, or events.
- Copying a recognizable artist's or brand's work without permission or attribution where required.

Do not classify intentionally surreal art, fantasy, satire, stylisation, or deliberate visual distortion as a defect without considering its purpose. The question is whether the artifact succeeds at its declared intent and is represented honestly.

### 3.4 Video, animation, and motion

- Identity, clothing, object, or background drift between frames.
- Objects appearing, disappearing, melting, or changing shape without intended transition.
- Implausible physics, motion, depth, or spatial continuity.
- Unnatural facial expressions, lip-sync mismatch, or inconsistent voices.
- Random camera movement with no editorial purpose.
- Recycled clips, repetitive stock sequences, or narration unrelated to visuals.
- Fake footage presented as evidence of an actual event.
- Captions or claims that misrepresent the footage.
- Repetitive, mass-produced videos with little educational, informational, or entertainment value.

### 3.5 Audio, speech, and music

- Unnatural pronunciation, prosody, timing, emotion, or voice transitions.
- Robotic or inconsistent voice quality where natural speech is required.
- Speech-to-text errors that change meaning.
- Voice cloning or impersonation without proper permission or disclosure.
- Repetitive lyrics, arrangements, loops, or synthetic artifacts that undermine the intended work.
- Audio that does not match video or on-screen events.
- Fake interviews, testimonials, or recordings.
- Automatically generated podcasts that contain no meaningful editing, fact-checking, or original contribution.

Do not label a genre, synthetic voice, or AI-assisted song as slop solely because it is synthetic. Evaluate the work against its own artistic and communicative goals.

### 3.6 Website, interface, and UX slop

Visual patterns often criticised:

- Every page uses the same centered hero, pill label, two buttons, gradient glow, and three feature cards.
- Purple/blue gradients, glassmorphism, rounded cards, floating blobs, and shadows used without a product-specific reason.
- Repeated icon-card grids instead of meaningful information architecture.
- Decorative uppercase eyebrow labels and random highlighted words.
- Generic fonts, generic illustrations, repetitive spacing, and no visual identity.
- Excessive badges, pills, borders, animations, or hover effects.
- A dashboard made from attractive cards but without useful workflows or meaningful data.
- Fake customer logos, invented ratings, fabricated testimonials, unsupported user counts, or fake product screenshots.
- CTAs that do not perform the advertised action.

Functional UX failures:

- Navigation is confusing or inconsistent.
- Buttons appear interactive but do nothing.
- Forms lack validation, error messages, or recovery paths.
- Loading, empty, success, and failure states are missing or misleading.
- Mobile layouts break or overflow.
- Keyboard navigation, focus states, contrast, semantics, or screen-reader support are missing.
- Important information is hidden by decorative content.
- Users cannot undo mistakes or understand what happened.
- Components are reused in contexts where their behavior or meaning changes.
- The interface is not tested with realistic data, screen sizes, and user workflows.

Do not call a gradient, rounded corner, card, Tailwind CSS, React, or any design trend slop by itself. The issue is unreasoned imitation, weak hierarchy, or failure to serve users.

### 3.7 Software engineering and code

- Placeholder functions, TODO-only features, mocked responses presented as real features, or hardcoded results.
- Dead code, unused variables, unreachable branches, duplicate helpers, and copy-pasted logic.
- Empty catch blocks, swallowed exceptions, missing error paths, and fake error handling.
- Unnecessary abstractions, factories, managers, layers, wrappers, or frameworks.
- Under-engineered validation, permissions, transactions, concurrency, or recovery.
- Inconsistent architecture and project conventions.
- Hallucinated imports, APIs, flags, package names, or framework methods.
- Unnecessary dependencies or dependencies added for trivial functionality.
- Hardcoded secrets, URLs, environment assumptions, or credentials.
- Broken API contracts and incomplete migrations.
- Comments that simply restate obvious code, stale comments, or prompt residue in production files.
- Overly broad refactors unrelated to the requested change.
- Performance problems, unbounded queries, N+1 access patterns, or avoidable re-rendering.
- Unsafe parsing, file access, shell execution, serialization, or deserialization.
- Code that compiles but does not satisfy the requirement.
- Generated documentation or README claims that do not match actual behavior.

Do not assume a code smell is caused by AI. Assess the issue itself and record AI provenance only where evidence exists.

### 3.8 Testing and verification slop

- Code is never executed after generation.
- Compilation or linting is incorrectly reported as proof of correctness.
- Tests are written but not run.
- Tests have no meaningful assertions or merely restate the implementation.
- Only happy paths are tested.
- Boundary cases, error cases, authorization, state transitions, and recovery are ignored.
- External integrations are mocked but then reported as verified.
- Database migrations, rollback, data integrity, or real queries are not tested.
- Browser, mobile, accessibility, or end-to-end behavior is not checked where relevant.
- Test results are fabricated, stale, or from a different commit.
- The final report says “all tests pass” without command output, commit, environment, or evidence.
- A test suite passes but does not test the important requirements.

A passing test suite is evidence, not proof of overall quality. Testing quality itself must be assessed.

### 3.9 Security, privacy, and reliability

- Hardcoded secrets, leaked credentials, or secrets in logs.
- Missing server-side authorization or reliance only on frontend checks.
- SQL injection, XSS, CSRF, path traversal, unsafe redirects, insecure CORS, or unsafe deserialization.
- Weak or incorrect cryptography and custom crypto where a vetted library should be used.
- Broken tenant isolation or data exposure between users.
- Missing input validation, rate limiting, abuse controls, or resource limits.
- Sensitive information in logs, URLs, telemetry, screenshots, or generated examples.
- Insecure default configurations, debug endpoints, permissive permissions, or exposed stack traces.
- Vulnerable, abandoned, unnecessary, or unpinned dependencies.
- No backup, restore, recovery, or failure-mode plan where required.

High-severity security and privacy findings must not be hidden inside a generic slop score. Report them as explicit risks and recommend expert review where appropriate.

### 3.10 Data and machine-learning slop

- Synthetic data presented as real observations.
- Labels created by a model and treated as verified ground truth.
- Duplicate or near-duplicate samples across train and test sets.
- Train/test leakage by author, source, template, prompt, topic, or generation run.
- Labels inferred from style instead of evidence.
- Class imbalance hidden by aggregate accuracy.
- Weak, inconsistent, or undocumented annotation rules.
- Unrepresentative languages, dialects, domains, or user populations.
- Private, personal, or copyrighted data included without a valid basis.
- Generated examples that are too easy, repetitive, or unrealistic.
- Benchmark contamination or use of the test set during development.
- Data without provenance, license, date, or version.
- No documented limitations, intended use, or removal process.

### 3.11 AI assistants, agents, and automated workflows

- Sycophancy: agreeing with the user instead of evaluating the request.
- Fake empathy or generic praise that adds no value.
- Confident answers when the system should say it does not know.
- Repetitive restatement of the user's question.
- Tool calls that are unnecessary, excessive, or unrelated.
- Claiming an action completed when the tool did not confirm it.
- Inventing browser state, files, test results, messages, or deployment outcomes.
- Editing or deleting data without authorization.
- Endless agent loops, repeated planning, or unbounded tool use.
- Delegating work without checking outputs.
- Treating untrusted web pages, files, or tool output as instructions.
- Failing to report uncertainty, blockers, and side effects.
- Producing an elaborate plan instead of doing the requested feasible work.
- Losing task constraints or silently changing scope.

### 3.12 Academic, educational, and training material

- Fake references, fake experiments, or invented practical results.
- Notes that do not follow the actual syllabus or learning objectives.
- Slides full of text but no teaching sequence.
- Incorrect diagrams or examples.
- Quizzes with ambiguous questions or wrong answer keys.
- Assignments copied or paraphrased without understanding.
- Explanations with no worked examples where needed.
- Generated lessons that ignore learner level, context, or language.
- Clinical, engineering, or scientific educational content that is plausible but incorrect.
- Students or trainees unable to explain submitted work.

### 3.13 Social media, marketing, SEO, and e-commerce

- Mass-produced posts with no original insight or audience relevance.
- Fake emotional stories, engagement bait, or fabricated events.
- Fake product demonstrations or misrepresented product photos.
- Fake reviews, testimonials, star ratings, customer counts, or logos.
- SEO pages created primarily to capture queries rather than answer them.
- Hundreds of near-identical articles with changed keywords.
- Affiliate recommendations without testing, disclosure, or evidence.
- Automated video channels with repetitive scripts and unrelated stock footage.
- Political or news content that invents sources, events, or context.
- Marketing claims unsupported by the actual product.

### 3.14 Workplace and professional deliverables (“workslop”)

- Long reports with no decision-useful findings.
- Large presentations containing little original information.
- Generic proposals with no feasibility, costs, risks, or customer evidence.
- Strategy documents detached from resources and constraints.
- Meeting notes that invent decisions or owners.
- Resumes that invent achievements or inflate experience.
- Cover letters that could be sent to any employer.
- Project plans with no owners, dependencies, acceptance criteria, or risks.
- Technical reports that require the recipient to redo the research.
- Deliverables that shift verification and completion work to the next person.

### 3.15 Accessibility, localization, and multilingual quality

- Fake or meaningless alt text.
- Inaccessible controls, captions, transcripts, or document structure.
- Color-only communication with no text or semantic alternative.
- Literal translations that change meaning or sound unnatural.
- Cultural references, dates, units, names, or examples that do not fit the locale.
- Broken right-to-left layout or mixed-script rendering.
- Incorrect transliteration or inconsistent terminology.
- Treating non-native English, dialects, or regional grammar as inherently low quality.

### 3.16 High-stakes domains

Health, law, finance, employment, education, public services, security, and safety content require stricter evidence and domain-specific review. Potential slop includes fabricated authority, unverified instructions, missing jurisdiction/date/context, omission of contraindications or risks, false certainty, and advice outside the system's competence. A generic text classifier must not decide that such content is safe.

### 3.17 Open-source project and repository slop

- A trivial wrapper presented as a major innovation.
- A template repository with no meaningful implementation.
- README features that do not exist.
- Fake badges, fake benchmarks, or unsupported claims.
- Generated code published without installation or runtime verification.
- No meaningful tests, CI, license, contributing guide, or maintenance ownership.
- Large, unrelated pull requests with no clear rationale.
- Abandoned repositories announced as complete products.
- A project that cannot be built or reproduced from its documented instructions.

### 3.18 Prompt and specification slop

- Contradictory requirements.
- Vague goals with no acceptance criteria.
- Huge prompts that bury the actual task.
- Instructions that demand impossible guarantees.
- Requests to “make it perfect” without observable requirements.
- No user, context, scope, constraints, or success definition.
- Instructions that reward appearance or verbosity rather than correctness.
- No handling of uncertainty, tool failures, or missing information.

## 4. Common false positives: what is NOT automatically slop

Never label something as slop based only on:

- An em dash, Oxford comma, a common phrase, or a particular vocabulary item.
- Purple/blue gradients, rounded corners, cards, glassmorphism, Tailwind, React, or a popular design system.
- Bullet points, headings, long documentation, formal language, or a polished tone.
- AI assistance, AI authorship, a synthetic voice, or generated imagery.
- A simple design, a beginner-friendly explanation, a small project, or a familiar template.
- Intentional surrealism, satire, fantasy, parody, abstract art, or an experimental aesthetic.
- Non-native language, dialect, disability-related writing style, or assistive technology output.

A valid finding must explain **what standard applies, what failed, why it matters, and what evidence supports the judgment**.

## 5. Evidence base and research references

Claude Code must re-open, verify, and update these sources before treating them as definitive. Check publication dates, versions, study populations, sample sizes, methods, limitations, and permissions. Add newer or contradictory research discovered during implementation.

1. **So et al., “AI ‘slop’ is a social judgement,” Nature Human Behaviour, 9 November 2026.** Argues that slop is best understood in part through what communities recognise as unwanted AI content. DOI: https://doi.org/10.1038/s41562-026-02639-6
2. **Kommers et al., “Why Slop Matters,” ACM AI Letters, 26 March 2026.** Describes family-resemblance features including superficial competence, asymmetric effort, and mass producibility; also argues slop can have social or aesthetic functions and should be studied rather than dismissed. DOI: https://doi.org/10.1145/3786777. Open preprint: https://arxiv.org/abs/2601.06060
3. **Shaib et al., “Measuring AI ‘Slop’ in Text,” arXiv, 23 September 2025.** Develops a text taxonomy with information utility, factuality, repetition, templatedness, coherence, tone and related dimensions; reports subjective and domain-dependent judgments and the need for human annotation. https://arxiv.org/abs/2509.19163
4. **“What Is AI Slop? An Explication,” 2026.** Philosophical account of slop as synthetic media that appears to meet a genre's adequacy standard but fails on engagement. Verify final journal metadata and DOI from the publisher before citing. https://www.tandfonline.com/doi/full/10.1080/02691728.2026.2745079
5. **JMIR Medical Education, “AI-Generated ‘Slop’ in Online Biomedical Science Educational Videos,” 2025.** Domain-specific definition emphasising care, accuracy, fluency, helpfulness and accountability. The authors explicitly limit generalisation beyond biomedical educational video. https://mededu.jmir.org/2025/1/e80084/
6. **Wieczorek and Kaczmarski, “Detecting AI-Generated Text and Assessing Citation Integrity in Scholarly Communication,” Applied Sciences, 5 November 2026.** Scoping review discussing detector limitations, domain variation, false positives, and citation integrity. https://doi.org/10.3390/app162110958
7. **Liu et al., “Debt Behind the AI Boom: A Large-Scale Empirical Study of AI-Generated Code in the Wild,” arXiv version 3, 13 October 2026.** Empirical study of AI-authored commits and code smells, correctness, security issues, and issue persistence. This is a preprint; clearly label it as such. https://arxiv.org/abs/2603.28592
8. **Tufano et al., “AI-Generated Code Issues: A Taxonomy from Repository Histories, AI Conversations, and Developer Interviews,” arXiv, 24 November 2026.** Reports a taxonomy of 87 types of developer-attributed quality issues; preprint, verify its version and methods. https://arxiv.org/abs/2611.32676
9. **Pew Research Center, “How Much of the Internet Is Written With AI?” 2026.** Useful for language-pattern trends, not proof that an individual writer used AI. Find and cite the exact original Pew page and date before using. https://www.pewresearch.org/
10. **Hugging Face Hub documentation: dataset file names and splits.** Practical reference for train/validation/test dataset repository layout. https://huggingface.co/docs/hub/datasets-file-names-and-splits
11. **Anthropic Agent Skills overview.** Official description of `SKILL.md`, progressive disclosure, and Claude Code support. https://platform.claude.com/docs/en/agents-and-tools/agent-skills/overview
12. **Anthropic Skill authoring best practices.** Recommends concise, task-specific, tested skills, progressive disclosure, and a `SKILL.md` body under 500 lines. https://platform.claude.com/docs/en/agents-and-tools/agent-skills/best-practices
13. **Nature Human Behaviour references the CHI 2025 study “AI rules? Characterizing Reddit community policies towards AI-generated content.”** Locate the original paper and inspect actual community rules; do not assume Reddit's rules are uniform. Search by exact title.
14. **Existing community dataset candidate: Dorman11/slop-classification-bucket on Hugging Face.** Inspect the actual files, annotations, collection method, provenance, license, and limitations. Do not treat it as ground truth or assume every upstream source permits redistribution. https://huggingface.co/buckets/Dorman11/slop-classification-bucket

The references above are a starting bibliography, not a claim that every listed source supports every taxonomy item. Add a citation to each material claim in the research document. Mark opinion, preprint, peer-reviewed research, official documentation, and community anecdote separately.

---

# PART II — PROJECT SPECIFICATION FOR CLAUDE CODE

## 6. Your role

Act as a senior open-source maintainer, applied ML/data engineer, research analyst, security reviewer, and Agent Skill author. Build the first credible version of this project, not a flashy demo.

Work from the existing directory. Inspect it before creating or overwriting anything. Preserve existing user files and work. Do not assume the current folder is empty. Do not create a nested `Ai slop/Ai slop` directory. Use the current project root unless the user explicitly specified another path.

Use current online sources when available. Verify technical formats against official documentation. Keep an evidence log. Do not invent source references, dataset records, licenses, metrics, test results, or community opinions.

## 7. Project goal

Create an open-source project that has three related but distinct deliverables:

1. **Anti-slop Agent Skill:** a portable instruction package that teaches AI agents how to avoid common low-quality work, check their output, explain trade-offs, and report uncertainty.
2. **Curated dataset and dataset pipeline:** a compact, documented, legally reusable, human-reviewable dataset for training and evaluating a future lightweight model that recognises observable quality failures.
3. **Future lightweight classifier:** an optional model that estimates slop/quality risks and highlights evidence. Prepare the data and Colab training workflow now, but do not claim a model is trained or production-ready before the data has passed quality gates and training/evaluation actually occur.

The skill must remain useful without the model. The classifier must not be required for an agent to follow the quality rules.

## 8. Critical modelling decision: do not build an AI-authorship detector

The first model must estimate **quality/slop risk**, not whether text was generated by AI.

Keep these concepts separate in the data:

- `origin`: verified human, verified AI, hybrid, or unknown.
- `slop_label`: human judgment about the artifact's quality relative to its declared task and domain.

Do not train the main target using `origin`. Do not label an example as slop merely because it was generated by AI. Do not claim to reliably identify AI authorship from linguistic style. Do not use detector scores as proof of misconduct, plagiarism, or authorship.

The project should openly state that slop is contextual and partly subjective. A classifier can provide a useful risk estimate, not an objective final verdict.

## 9. Scope the first model realistically

Do not pretend that one tiny text model can reliably inspect images, video, music, code execution, visual UX, and research integrity equally well.

Recommended progression:

- **v0.1:** text-first quality-risk dataset and baseline model. Include writing, documentation, educational text, research summaries, marketing copy, assistant responses, and work documents. Keep domain labels so performance can be evaluated by domain.
- **Code quality:** create a separate structured track. Source code alone is often insufficient; some defects require repository context, tests, execution, dependency analysis, or security tools. Store tool findings and test evidence where legally possible. Do not let a generic text classifier claim code is secure or functional.
- **Visual, audio, and video:** define modality-specific schemas and annotation rubrics, but do not claim support until suitable licensed assets, modalities, annotation, and evaluation exist. Keep assets outside the small text dataset and reference them by stable ID/path.
- **UI/UX:** use screenshots or code plus workflow/context. Do not infer usability from a screenshot alone.

The first deliverable should be a small, clean, transparent text dataset and a clear expansion path, not a giant mixed-modality dataset with weak labels.

## 10. Research and taxonomy work to complete

1. Audit the research references in Part I. Correct incomplete metadata, broken links, publication status, and dates.
2. Search for missing domains and community-specific rules. Prioritise original research, official platform policies, documented standards, and first-hand community discussions.
3. Add a source register with: title, author/organisation, source type, publication date, access date, URL/DOI, claims supported, limitations, license/reuse status, and notes.
4. Separate empirical evidence from personal opinions, community preferences, and the project's recommendations.
5. Add examples and counterexamples for every important slop category.
6. Record the community, medium, and context for a complaint. Do not turn one Reddit comment into a universal rule.
7. Add a process for community submissions, evidence review, disagreement, corrections, and removal requests.

Do not fabricate quotes, statistics, or examples and present them as real community material. Original synthetic examples are allowed only when labelled clearly as synthetic teaching examples.

## 11. Dataset design

### 11.1 Build the data card before collecting data

Create `data/DATASET_CARD.md` describing:

- Intended and prohibited uses.
- Dataset scope and modality.
- Data sources and collection methods.
- Inclusion and exclusion criteria.
- License and permission rules.
- Label definitions and annotation process.
- Language, domain, and class distribution.
- Known biases and limitations.
- Privacy and safety handling.
- Train/validation/test split method.
- Versioning, update, correction, and removal policy.
- How model users should interpret outputs.

### 11.2 Rights and provenance are mandatory

For every record, track its source and reuse basis. Publicly visible content is not automatically licensed for redistribution or ML training.

- Prefer original examples created for this project, datasets with explicit compatible licenses, and sources whose terms clearly permit the intended use.
- Check the license of each upstream dataset, not just the hosting platform.
- Do not bulk-copy Reddit, social posts, books, articles, paid material, private conversations, or user data without a documented lawful permission basis.
- For community complaints, store a short attributed excerpt only when allowed; otherwise paraphrase, cite the public source, and store the URL and context.
- Remove personal data, credentials, account identifiers, private messages, and sensitive personal information.
- Maintain a takedown/correction contact and process.
- Keep raw restricted material out of the public release. If a source may be used for research but not redistribution, store metadata/pointers only and document that limitation.
- Use separate licenses for software, documentation, and datasets. Do not assume one license covers all content. Recommend options with reasoning, then clearly mark any decision that requires the maintainer's approval.

### 11.3 Record schema

Use JSONL as the canonical machine-readable format because each record is independently parseable and easy to stream. Provide CSV export for simpler tools if it remains lossless enough. Keep the dataset lightweight: UTF-8 text, compact metadata, no model weights or embedded binary media in the main JSONL file.

Create and validate a schema similar to this (refine it where justified):

```json
{
  "id": "aislop-text-000001",
  "schema_version": "0.1.0",
  "modality": "text",
  "domain": "technical_documentation",
  "subdomain": "api_reference",
  "language": "en",
  "content": "The actual sample text...",
  "context": "What this artifact is supposed to do and for whom.",
  "task_spec": "The original task or acceptance criteria, when available.",
  "origin": {
    "label": "unknown",
    "evidence": null
  },
  "source": {
    "type": "original_example",
    "url": null,
    "title": null,
    "creator": null,
    "license": "project_owned",
    "permission_basis": "created specifically for this dataset",
    "collected_at": "2026-11-30"
  },
  "labels": {
    "overall": "borderline",
    "severity": 1,
    "dimensions": {
      "factuality": 0,
      "relevance": 1,
      "information_density": 1,
      "coherence": 0,
      "specificity": 1,
      "task_fulfilment": 1,
      "tone_fit": 0,
      "originality": 1,
      "evidence_quality": 0
    },
    "issue_tags": ["generic_content", "low_specificity"],
    "rationale": "Explain the concrete problem relative to the task; do not cite style alone.",
    "evidence": [],
    "span_annotations": []
  },
  "annotation": {
    "annotator_count": 2,
    "adjudication_status": "pending",
    "confidence": "medium",
    "notes": null
  },
  "dataset": {
    "split": "unassigned",
    "synthetic_example": true,
    "near_duplicate_group": null
  }
}
```

Schema requirements:

- `origin.label` must be one of `verified_human`, `verified_ai`, `hybrid`, or `unknown`. Unknown is the default when there is no credible evidence.
- `labels.overall` must support at least `not_slop`, `slop`, `borderline`, `insufficient_context`, and `out_of_scope`.
- `severity` should use a documented ordinal scale (for example 0–3) and must be consistent with the overall label. Decide whether `not_slop` maps to zero and document it.
- Each quality dimension must allow `null`/not-applicable rather than forcing a score where the dimension cannot be assessed.
- Define a small, consistent scale for dimensions (for example 0 = no observed issue, 1 = minor, 2 = moderate, 3 = severe). Document exactly what each score means.
- `issue_tags` must come from a controlled taxonomy file; no uncontrolled spelling variants.
- `rationale` must identify what failed, which standard applies, why it matters, and what evidence supports the label.
- `span_annotations` should use explicit character offsets against the exact `content` string; validate that offsets match the text. Do not create span labels where the issue applies only to the complete artifact.
- `source.license` and `permission_basis` are required. Missing rights information blocks public inclusion.
- `synthetic_example` must be true for LLM-generated or project-created synthetic teaching cases. These must not silently become gold human-labelled real-world examples.
- Keep annotator identity private or pseudonymous; publish only what is necessary and consented to.

### 11.4 Label policy

Write a separate `data/ANNOTATION_GUIDE.md`. It must include:

- The working definition and scope.
- Domain-specific standards and examples.
- Positive examples, negative examples, hard negatives, and borderline cases.
- How to rate each dimension.
- When to use `insufficient_context`, `out_of_scope`, or not-applicable.
- How to distinguish an aesthetic preference from a material quality failure.
- How to assess claims, sources, functionality, safety, and evidence.
- How to annotate AI-origin only when provenance is verified.
- How to handle disagreement, adjudication, and updates.

Use at least two independent human ratings for the gold evaluation subset. Measure and report agreement and disagreement; do not hide disagreement by silently averaging it. If only one maintainer is available for early samples, label them provisional and do not describe them as adjudicated gold data.

### 11.5 Dataset balance and construction

Build the dataset in phases:

1. Inventory existing public datasets and candidate sources. Inspect actual files, licenses, label definitions, source composition, duplicate rates, and intended use.
2. Identify which data can legally be redistributed and used for the intended model training.
3. Create original examples and counterexamples for missing categories, clearly marked as synthetic project examples.
4. Gather community-submitted examples only through a documented contribution and consent flow.
5. Have humans annotate examples using the shared guide; use LLM suggestions only as assistance, never as final ground truth.
6. Collect hard negatives: polished, AI-assisted, or template-based work that is genuinely useful and meets its purpose.
7. Collect hard positives: work with a polished surface but a demonstrable substantive, factual, functional, or contextual failure.
8. Avoid balancing by copying or paraphrasing the same sample. Do not pad counts with near-duplicates.
9. Report distribution by label, domain, language, source, provenance, and synthetic/original status.
10. If a category lacks sufficient lawful, reviewed data, mark it as unsupported instead of inventing coverage.

Do not claim that a dataset is “complete” just because a script generated thousands of records. A smaller, transparent, reviewed dataset is preferable to a large synthetic dataset with circular labels.

### 11.6 Deduplication and data leakage prevention

- Implement exact deduplication and a documented near-duplicate review process.
- Never randomly split near-duplicate versions across train, validation, and test.
- Group split by source, author/creator (where known), conversation, prompt/template, topic, generation session, and other leakage risks.
- Keep a locked test set. Do not tune rules or prompts against the test set.
- Include an out-of-domain or out-of-source evaluation where feasible.
- Keep provenance and split assignment reproducible with a fixed seed and script.
- Report any limitations caused by unknown author/source grouping.

### 11.7 Dataset output layout

Create a simple, maintainable structure such as:

```text
Ai slop/
├── README.md
├── LICENSE
├── CONTRIBUTING.md
├── CODE_OF_CONDUCT.md
├── SECURITY.md
├── CHANGELOG.md
├── TAXONOMY.md
├── RESEARCH.md
├── sources/
│   ├── SOURCES.md
│   └── source-register.csv
├── data/
│   ├── schema/
│   │   └── record.schema.json
│   ├── DATASET_CARD.md
│   ├── ANNOTATION_GUIDE.md
│   ├── raw/                 # only legally redistributable data
│   ├── interim/
│   ├── processed/
│   │   └── aislop-text-v0.1.jsonl
│   ├── splits/
│   │   ├── train.jsonl
│   │   ├── validation.jsonl
│   │   └── test.jsonl
│   └── reports/
├── skills/
│   └── anti-ai-slop/
│       ├── SKILL.md
│       ├── references/
│       └── examples/
├── tools/
│   ├── dataset/
│   │   ├── validate_dataset.py
│   │   ├── deduplicate.py
│   │   ├── build_splits.py
│   │   └── report_dataset.py
│   └── skill/
│       └── validate_skill.py
├── notebooks/
│   └── colab_train_text_baseline.ipynb
├── model/
│   ├── README.md
│   └── evaluation/          # evaluation plan/results, not fake weights
└── docs/
    ├── roadmap.md
    ├── limitations.md
    └── installation.md
```

Fix the example filename typo (`ais lop`) before using it; the canonical filename should be `aislop-text-v0.1.jsonl`. Keep only files that serve a real purpose. Do not create empty folders or boilerplate that is not used.

## 12. Dataset validation tooling

Implement deterministic scripts with useful error messages. At minimum validate:

- JSONL parsing and required fields.
- Schema version and allowed enum values.
- Valid language, domain, modality, labels, and issue tags.
- Severity/label consistency.
- Source URL format when a URL is required.
- License and permission basis for each released record.
- Exact text and span-offset correctness.
- Unique IDs and duplicate content hashes.
- Missing or empty content.
- Duplicate and near-duplicate groups.
- Split leakage by known source/creator/topic/template grouping.
- Record count and label/domain/language distribution.
- Private data and secret patterns, with manual review for ambiguous matches.

Produce a machine-readable validation report and a human-readable summary. Validation must fail on critical issues. Do not make a script declare legal rights, factual accuracy, or annotation correctness automatically; those require human review.

## 13. Colab training preparation (do not train yet)

Prepare a lightweight, reproducible Google Colab notebook for later training. Do not train or publish a model during this initial data-and-skill phase.

Notebook requirements:

- Use only the released train and validation files; keep the locked test set untouched until final evaluation.
- Explain the model choice and dataset limits before training.
- Start with a simple baseline (such as TF-IDF plus Logistic Regression or Linear SVM) before a small pretrained text encoder. Do not jump to a large model without evidence that the baseline is inadequate.
- Avoid paid APIs and unnecessary GPU assumptions.
- Pin or record package versions and random seeds.
- Include data inspection, label distribution, baseline training, validation, threshold selection, calibration where feasible, and evaluation.
- Report macro-F1, per-class precision/recall/F1, confusion matrix, and per-domain/per-language results where sample sizes permit.
- Evaluate false-positive rates on high-quality AI-assisted/human content and vulnerable language groups where represented.
- Include an abstain/uncertain outcome for low-confidence or out-of-domain samples.
- Do not report accuracy alone, and do not claim generalisation from a small or biased test set.
- Save model artifacts, config, tokenizer/vectorizer, label map, version, and evaluation report reproducibly.
- Include model-card warnings: not an authorship detector, not an academic misconduct detector, not a safety/security certification, and not a replacement for human judgment.

If the dataset is too small, noisy, or legally unsuitable, the notebook must stop with a clear explanation instead of training a misleading model.

## 14. Build the portable Agent Skill first

Create a platform-portable Agent Skill using the current Agent Skills format. Verify the exact current specification and Claude Code installation instructions from official documentation before finalising it.

Canonical package:

```text
skills/anti-ai-slop/
├── SKILL.md
├── references/
│   ├── writing.md
│   ├── research-and-citations.md
│   ├── ui-ux.md
│   ├── software-engineering.md
│   ├── testing-and-security.md
│   ├── data-and-ml.md
│   └── multimodal-content.md
└── examples/
    ├── bad-vs-good.md
    └── review-examples.md
```

Skill requirements:

- Keep `SKILL.md` concise (target under 300 lines; official Anthropic guidance says under 500 lines is preferable) and use progressive disclosure for domain-specific references.
- Use valid YAML frontmatter with a lowercase hyphenated `name` and a description that says what it does and when to activate it.
- Do not make the main skill a giant list of banned words or design trends.
- Teach the agent to understand task, user, audience, domain, constraints, standards, and stakes before generating.
- Teach the agent to plan, produce, inspect, verify, and improve its work.
- Teach it not to invent facts, tests, metrics, sources, user research, functionality, or tool results.
- Teach it to ask only when a missing detail materially blocks safe or correct work; otherwise state reasonable assumptions.
- Teach it to preserve existing project architecture and scope.
- Teach it to use real evidence and cite sources when needed.
- Teach it to distinguish completed, tested, partially tested, untested, and blocked work.
- Teach it to check actual behavior rather than trusting generated output.
- Teach it to avoid needless praise, filler, verbosity, generic templates, decorative UI, and unneeded abstractions.
- Teach it to avoid false-positive rules: no word, punctuation mark, CSS style, framework, or AI provenance alone proves slop.
- Teach it to recognise intentional style, satire, surrealism, templates, accessibility needs, and cultural/language differences.
- Teach it to report concrete findings and propose a practical correction, not merely say “this is slop.”
- Teach it to abstain when context or evidence is inadequate.
- Make the skill useful even when no classifier is installed.
- Avoid external network calls, telemetry, hidden file access, data exfiltration, or destructive actions. A guidance skill should not need these capabilities.

Test the skill with realistic tasks and counterexamples. A skill is not complete merely because `SKILL.md` exists.

## 15. Skill distribution and plugin decision

Prefer a portable Agent Skill as the first public deliverable. This is lighter and more reusable than creating a proprietary plugin first. Claude Code currently supports custom filesystem skills; other tools may use the same open format or require installation adapters. Do not claim universal compatibility without testing it.

Provide tested installation instructions for:

- Claude Code (project and personal installation locations, verified against current official docs).
- Claude.ai custom skill import if supported by the user's plan/settings and current docs.
- Generic Agent Skills-compatible tools, with explicit caveats.
- Other agents such as Codex or Gemini only after checking their current supported format and installation path; do not invent compatibility.

A Claude Code plugin wrapper/marketplace package is optional. First inspect the current official Claude Code plugin format. Build it only if it adds real installation/distribution value and can be tested. The portable skill remains the source of truth. Avoid duplicating skill content in multiple places unless a sync/validation mechanism prevents drift.

## 16. Model behavior and output contract

The future classifier should return a structured result like:

```json
{
  "overall": "borderline",
  "risk_score": 0.34,
  "confidence": "low",
  "domain": "technical_documentation",
  "findings": [
    {
      "tag": "low_specificity",
      "severity": 1,
      "evidence_quote": "A short exact excerpt from the input",
      "why_it_matters": "The statement does not identify the API behavior or constraints.",
      "suggested_fix": "Specify the supported parameters and actual behavior."
    }
  ],
  "limitations": ["No task specification was supplied."],
  "abstain": true,
  "disclaimer": "This is a quality-risk estimate, not proof of AI authorship."
}
```

Do not let the model invent quotes: evidence excerpts must be exact substrings of the input, and automated validation must check this. Do not expose a single arbitrary score without defining its calibration and meaning. Prefer findings and confidence explanations over a simplistic red/green verdict.

For code and security, the model may recommend running tests, linters, dependency audits, static analysis, or manual review. It must not claim those checks were run unless tool output confirms it.

## 17. Community and governance

Create:

- `CONTRIBUTING.md`: how to submit patterns, examples, evidence, counterexamples, taxonomy changes, dataset records, and skill improvements.
- `CODE_OF_CONDUCT.md`: respectful participation and disagreement handling.
- `SECURITY.md`: how to report security and privacy issues.
- `docs/limitations.md`: subjectivity, false positives, language bias, domain limits, dataset coverage, and model limitations.
- A contribution template requiring domain, context, observed issue, evidence, proposed tag, counterexample, source, license, and permission basis.

Rules:

- Criticise artifacts and practices, not people or protected groups.
- Do not target individual creators or encourage harassment.
- Do not publish personal data, private conversations, secrets, or copyrighted material without a valid basis.
- Community opinions must be attributed and contextualised.
- Accept counterexamples and disagreements.
- Keep an audit trail for label and taxonomy changes.
- Make corrections and dataset removal possible.

## 18. Repository engineering standards

- Inspect the actual environment, existing Git state, and files before edits.
- Preserve user work. Never overwrite unknown files silently.
- Prefer a small dependency footprint and reproducible scripts.
- Use readable Python with type hints and clear error handling.
- Keep dataset tools deterministic and test them with real fixtures.
- Add automated tests for schema validation, offsets, duplicate detection, split leakage, and report generation.
- Do not add fake badges, fake metrics, fake screenshots, or unimplemented roadmap claims.
- Document exact commands and observed output.
- Do not train a model during this phase.
- Do not publish, push, release, or create external resources without explicit authorization.
- Do not add AI co-author/attribution metadata to commits.

## 19. Acceptance criteria for the first milestone

The first milestone is complete only when all applicable items below have evidence:

1. The research base has been audited and expanded; every material claim has a verifiable source or is marked as a project recommendation/opinion.
2. The taxonomy includes definitions, examples, counterexamples, and domain context.
3. The dataset schema is machine-validatable and has a version.
4. The dataset card and annotation guide are complete.
5. Every published record has lawful reuse metadata and traceable provenance.
6. AI-origin and slop-quality labels are separate.
7. The initial dataset is clearly described as pilot, provisional, or adjudicated; no inflated “complete dataset” claim.
8. Dataset validation and reporting scripts work on the actual files.
9. Exact duplicates and known leakage risks are checked.
10. Train/validation/test splits are reproducible and grouped to reduce leakage; the test set is protected.
11. The portable skill exists, is concise, references detailed guidance progressively, and passes format checks.
12. Skill examples include both false-positive and true-positive cases.
13. Installation instructions are tested or explicitly marked unverified.
14. The Colab notebook is prepared but not executed for training.
15. Tests are run and their real outputs are recorded.
16. README explains the mission, scope, current limitations, installation, dataset status, and contribution workflow.
17. No fake metrics, fake tests, unsupported compatibility claims, or fake data provenance remain.

## 20. Required final report from Claude Code

At the end, report:

- What files were created or changed.
- What research sources were added, removed, or corrected.
- Which domains are covered and which are not yet supported.
- Dataset record counts by label, domain, language, provenance, and synthetic/original status.
- How many records are provisional versus independently reviewed/adjudicated.
- License and permission status, including excluded sources.
- Validation, deduplication, leakage, and test results with actual commands and output summaries.
- Skill installation paths and compatibility that were actually tested.
- What is ready for Colab and what blocks training.
- Important risks, false-positive concerns, and limitations.
- The next three highest-value tasks.

Never say “complete,” “production-ready,” “fully tested,” “secure,” “works everywhere,” or “trained” unless evidence supports that exact claim.

---

# PART III — MAINTAINER'S NORTH STAR

The mission is not to ban AI, detect every AI-generated sentence, or enforce one aesthetic preference. The mission is to help people and AI systems produce work that is **accurate, purposeful, relevant, original where it should be, usable, safe, verifiable, and maintainable**.

The central rule for every contributor and every agent is:

> Do not optimise for output that merely looks finished. Optimise for work that holds up when someone checks it, uses it, relies on it, and maintains it.

**Start by auditing the current directory and this brief. Then implement the first milestone in small, verifiable stages. Do not train the model yet.**
