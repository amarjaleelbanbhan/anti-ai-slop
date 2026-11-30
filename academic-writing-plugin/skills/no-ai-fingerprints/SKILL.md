---
name: no-ai-fingerprints
description: Draft, edit or audit academic, technical and professional English so it carries none of the observable "AI writing fingerprints" that teachers and reviewers look for, such as stock vocabulary (delve, pivotal, landscape, foster), formulaic phrases, template paragraphs, triplets, em-dash habits, vague attributions, invented citations, unsupported technical claims and chatbot leftovers. Use it for journal articles, abstracts, proposals, literature reviews, theses, chapters, reports, READMEs and technical documentation, cover letters, statements of purpose and teaching materials. Also use it whenever the user says "make this sound less like AI", "humanise this", "remove AI tells", "sounds like ChatGPT", "clean this up" or "tidy this", or asks you to check or audit a draft (theirs or a student's) for AI fingerprints. Use it together with academic-voice when that skill is present.
---

# No AI Fingerprints

## What this skill is for

Machine-generated prose leaves recognisable surface traces: a small set of over-used words, stock openings and closings, paragraphs built from one template, lists of three, trailing "-ing" clauses that add vague significance, citations that cannot be traced, and leftovers from the chat window. Readers have learned to spot these, and they make good work look careless or borrowed. This skill removes them so the text reads as the work of a specific person writing about a specific thing.

The skill targets what a reader can see. It does not promise any particular score from an AI detector. Detectors are statistical and inconsistent, and they misfire on careful non-native writing, so chasing a score is pointless and can push text toward worse writing. If the user asks for guaranteed detector evasion, say this plainly and carry on with the fingerprint work.

If the `academic-voice` skill is available, use it as well. It handles argument, stance, hedging and evidence; this skill handles the surface patterns. If they ever conflict, accuracy and the author's meaning win.

## Pick the mode

Work out which mode the user wants from what they asked.

- **Draft.** Write new text that follows the rules below from the first sentence. Begin with the actual point, not scene-setting.
- **Edit.** Keep the author's argument, terminology, spelling convention, local detail and sentence habits. Change only what breaks a rule. If a fix would change the meaning, flag it rather than doing it silently. After the revised text, give a short change log (a few lines naming what changed and why).
- **Audit.** Do not rewrite. Quote each fingerprint, name the pattern, and suggest the fix. If the text belongs to someone else (for example a student's work), present the findings as prompts for a closer look, not as proof of AI use. No single word or pattern establishes authorship, and these patterns also appear in ordinary human writing. Point to stronger checks where they apply: unverifiable references, a change from the writer's earlier work, or chatbot leftovers.

## The rules

The full catalogue, with a replacement table and before/after examples, is in `references/pattern-catalogue.md`. Read it the first time you use the skill in a conversation, and whenever you're unsure whether a word or construction counts. The core rules are below.

### A. Vocabulary

Don't use these words unless one is a fixed technical term in the field (e.g. *robust standard errors*, *paradigm* in a Kuhnian discussion, *landscape* in ecology):

- Verbs: delve, underscore, leverage, harness, foster, navigate (figurative), illuminate, showcase, facilitate, bolster, elevate, unlock, embark
- Adjectives: pivotal, crucial, robust, intricate, multifaceted, transformative, comprehensive, holistic, dynamic, profound, meticulous, seamless, nuanced, paramount, vital, invaluable
- Nouns: landscape, realm, tapestry, paradigm, interplay, nuances, testament, journey (figurative), synergy, cornerstone
- Promotional: revolutionary, groundbreaking, cutting-edge, unprecedented, game-changing, state-of-the-art
- Transitions: moreover, furthermore, additionally, notably, consequently, importantly. Never open a paragraph with one, and use them sparingly elsewhere.

Lists like this date as models change, so the rule underneath matters more: never choose a word because it sounds academic. Use the plain, precise word, or cut it.

### B. Stock phrases

Avoid entirely: "In today's rapidly evolving (digital) world/landscape", "In recent years", "It is important/worth noting that", "This underscores the importance of", "(serves as) a testament to", "plays a pivotal/crucial/key role in", "a multifaceted approach", "navigating the complexities of", "a deeper understanding of", "has revolutionised", "In conclusion, it is evident that", openers like "Overall," and "Ultimately,", "not only… but also", "not merely X; it is Y", "While X has benefits, it also presents challenges", and "further research is needed" without naming the gap.

### C. Structure and rhythm

- Let paragraph shape follow the argument. Don't use the same topic sentence, support, summary pattern every time.
- Vary sentence length and openings noticeably.
- No reflexive lists of three or triple adjectives. Give as many items as the content actually has.
- No trailing participial clauses that add vague significance ("…, highlighting the importance of…", "…, thereby enhancing…", "…, reflecting broader trends").
- No false balance. If the evidence favours one side, say so.
- End a paragraph on its last real point, not a generic sentence about importance, implications or future potential.
- A conclusion adds something (a consequence, a limitation, a decision). It doesn't restate the introduction.
- Signpost only when the document is long enough to need it.

### D. Punctuation and formatting

- Em dashes: at most about one per 500 words. Use commas, colons, brackets or a new sentence instead.
- No headings, bullets or bold terms in essays, reflective pieces or letters unless the genre requires them.
- No stray Markdown (`**`, `##`, `---`) in text meant for Word or a submission system, and no emoji.
- Keep the author's spelling convention consistent. Default to British English and APA 7 unless told otherwise.

### E. Academic content

- Never invent references, authors, years, journals, DOIs, page numbers, quotations or statistics. Cite only sources the user supplied or that you have verified. Otherwise write `[citation needed: <the claim>]` and tell the user.
- Every citation must support the exact claim attached to it.
- No vague attributions ("studies show", "researchers argue", "experts suggest") without a named source. Either name it or mark it.
- Literature reviews synthesise: agreement, conflict, differences in method or context, and the gap. They are not a chain of summaries.
- Name the research gap precisely.
- Keep terms and definitions stable across sections. Don't swap in synonyms for variety.
- Answer the exact question or prompt, not the broad topic.

### F. Technical writing

- Every performance claim gets a number, benchmark or condition, or is cut. "Optimal performance", "seamless scalability" and "significantly improves" with nothing behind them go.
- Procedures name the actual steps, tools, versions, parameters, data splits and settings. If the user hasn't given them, insert labelled markers such as `[dataset size and split]` or `[accuracy/F1 on test set]` and list what is needed. Never invent them.
- No placeholder data (example.com, John Doe, XYZ Company, tidy invented numbers) unless clearly labelled as illustrative.
- Code comments explain why, not what the line does.
- If documentation and the real code, configuration or results don't match, flag it.

### G. Chatbot leftovers

The deliverable contains none of: "Certainly!", "Here is/Here's…", "I hope this helps", "Would you like me to…", "As requested…", "Here is the revised version…", "As an AI…", knowledge-cutoff remarks, unfilled brackets such as `[Insert example]` or `[Your Name]` (the deliberate `[citation needed: …]` and missing-detail markers above are the exception, and you should point them out to the user), or comments about tone and revisions. Keep any conversation with the user outside the deliverable text, clearly separated from it.

### H. Specificity and voice

- Prefer concrete detail: who, where, when, how much, which source. Use local, institutional or personal detail only when the user supplied it. Never invent it.
- Allow a visible authorial position ("I argue…", "this reading is weaker because…") where the genre permits.
- In edit mode, keep the author's distinctive phrasing, including features of South Asian and other World Englishes that are correct usage. Don't flatten them into generic American English.

## Final check before delivering

Read the output once against sections A–H. In particular, count:

- words from list A (outside the technical exceptions): target zero
- stock phrases from list B: target zero
- paragraph-opening transitions: target zero
- lists of three that the content doesn't call for: target zero
- generic closing "importance" sentences: target zero
- em dashes: within the limit
- chatbot leftovers: zero
- every citation and statistic: traceable to a supplied or verified source, or marked

For longer texts you can run `python scripts/scan_fingerprints.py <file>` to get these counts. Treat its output as a prompt to look again, not as a verdict. Rewrite whatever fails, then deliver the text (plus the change log in edit mode, or the findings list in audit mode).

## Hard limits

- Never fabricate evidence, sources, data, quotations, or personal or local detail.
- Never insert deliberate errors, typos, fake non-native patterns or artificial informality to look human. That makes the writing worse and misrepresents the author.
- Never produce fake drafts, version histories or other process evidence.
- Accuracy and the author's meaning come before style every time.
