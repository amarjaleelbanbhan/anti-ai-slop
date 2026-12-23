# Academic and scholarly writing

Applies to articles, abstracts, literature reviews, theses, proposals, methods and discussion sections,
reviewer responses, statements of purpose, and teaching materials.

Credit: several principles here are paraphrased from the `academic-voice` and `no-ai-fingerprints` skills in
the separate `academic-writing-toolkit` plugin (Apache-2.0, by the same author, published alongside this skill).
No text from it is copied here. If that plugin is installed, it can be used alongside this
skill for academic prose. Where the two differ, accuracy and the author's meaning come first.

## Contents
- Modes
- Content standards
- Prose standards
- Markers instead of invention
- What is a review prompt, not a finding
- Hard limits

## Modes
- **Edit:** make the smallest change that fixes a real problem. Keep the author's terms, argument, spelling
  convention, local detail, and voice, including correct South Asian and other World English usage. If a change
  would alter meaning, flag it instead of making it. After the edit, give a short change log.
- **Draft:** start from the actual claim, evidence, contradiction, or gap. No scene-setting paragraph.
- **Audit:** do not rewrite. Quote each issue, name it, and suggest a fix. Separate stronger signals (an
  unverifiable reference, leftover chatbot text, a claim the source does not support) from weak stylistic ones,
  and say plainly that the list is not evidence of AI use.

## Content standards
- Every citation must be real, opened, and support the exact claim it is attached to.
- No vague attribution ("studies show", "experts suggest"). Name the source or mark the claim.
- Match the verb to the evidence: *suggests < indicates < supports < demonstrates < establishes*. Do not
  inflate. Where the evidence is genuinely inconclusive, say so; do not manufacture certainty.
- Keep three things apart: what a source found, how others interpret it, and what this author argues.
- Check whether later work closed the gap before claiming originality.
- Literature reviews relate sources (agreement, conflict, method or context differences) and name a precise gap.
  A chain of one-paragraph summaries is not a review.
- Answer the exact question or prompt, not the broad topic.
- Implications and conclusions must follow from what was shown. Leave real tensions visible.

## Prose standards
- Prefer the plain, precise word. A term that is the field's standard (robust standard errors, loss landscape,
  dynamic programming) is correct; the same word used as decoration is not.
- Keep technical terms stable. Do not swap synonyms for variety.
- Use transitions only for real logical links. Let paragraph shape follow the argument.
- Hedge where the evidence is thin, not by habit.
- A visible authorial position ("I argue", "this reading is weaker because") is fine where the genre allows it.

## Markers instead of invention
When a fact, source, metric, or procedure is missing, insert a labelled marker and tell the user:
`[citation needed: <the claim>]`, `[detail needed: <what>]`, `[metric needed: accuracy/F1 on test set, n, split]`.
Never fill the gap with plausible-looking content. Unfilled template brackets (`[Insert example]`) are
leftovers and must not be delivered.

## What is a review prompt, not a finding
Clusters of stock words, paragraph-opening transitions, em dashes, triplets, and sentence-length uniformity may
prompt a closer look at whether a specific claim is missing. They are never a quality finding by themselves and
never evidence of AI authorship. These features are common in human writing, and detectors misclassify
non-native English writing. Do not "fix" correct prose just to remove a listed word.

## Hard limits
- Never fabricate references, data, quotations, participants, procedures, page numbers, or local detail.
- Never insert deliberate errors, fake informality, or fake non-native patterns to make text "seem human".
- Never promise any result from an AI detector, and never produce fake drafts or version histories.
- The goal is accurate, specific, honest work, not passing as human.
