# Annotation guide (schema 0.2.0)

## Contents
1. Definition and scope
2. Before you label
3. Overall label and severity
4. Dimensions
5. Issue tags, rationale, evidence, spans, fix
6. Preference vs material failure
7. Checking claims, sources, functionality, safety
8. Origin
9. Independent annotation, disagreement, adjudication
10. Near-duplicate review
11. Domain notes
12. Calibration examples

## 1. Definition and scope
Label an artifact as slop when it presents itself as meeting the standard of its purpose but **materially fails
that standard in context**. Judge it against the task (`task_spec`), the audience, and the genre (`context`).
Never label by suspected AI use, and never by style alone.

v0.2 covers English prose in the seven domains in `TAXONOMY.md`. Code, UI, and media are `out_of_scope` for the
text dataset.

## 2. Before you label
Read `context` and `task_spec` first. Then ask:
- Do I know what this artifact is supposed to do, and for whom? If not, the label is `insufficient_context`.
- Can I check the claims that matter? If a check is needed and you could not do it, say so in the rationale and
  lower `annotation.confidence`.
- Is this a genre I can judge? If not (poetry, art, code), the label is `out_of_scope`.

## 3. Overall label and severity

| Label | Severity | Use when |
|---|---|---|
| `not_slop` | 0 | It meets its purpose. Minor dimension scores (1) are allowed |
| `borderline` | 1 | It partly meets its purpose. A reader can still use it but loses time or must fix something minor |
| `slop` | 2 (moderate) or 3 (severe) | It fails its purpose (2), or it misleads or does harm (3) |
| `insufficient_context` | null | The purpose or the needed evidence is missing, so no judgement is possible |
| `out_of_scope` | null | Outside the dataset's domains or modality |

The validator enforces these pairings. A slop label needs at least one dimension scored 2 or more, at least one
tag, evidence, and a suggested fix.

## 4. Dimensions
Score each dimension as null (not applicable or not assessable), 0 (no issue), 1 (minor), 2 (moderate), or 3 (severe).

- **factuality:** checkable statements are true. Score null if nothing is checkable.
- **relevance:** it addresses the task and the audience.
- **information_density:** useful content relative to length.
- **coherence:** consistent and logically ordered. Deliberate experimental form is not incoherence.
- **specificity:** task-specific detail rather than filler.
- **task_fulfilment:** the acceptance criteria are met.
- **tone_fit:** the register suits the channel and the stakes.
- **originality:** adds synthesis. Score null where originality is not expected (notices, reference pages).
- **evidence_quality:** claims are backed. Score null if no claim needs backing.

Do not score a dimension you cannot assess. Null is better than a guess.

## 5. Issue tags, rationale, evidence, spans, fix
- **Tags** come only from `data/schema/taxonomy.json`. Use every tag that applies (multi-label), and none that
  merely "might".
- **Rationale** states the standard, what failed, why it matters, and what supports it. Do not write "sounds like AI".
- **Evidence:** `quote` items must be exact substrings of `content`. `observation` items describe a check against
  the context (for example "the log shows 2 failures"). `external_check` items record a lookup you did, with what
  you looked up.
- **Spans** are character offsets into the exact `content` string. Use them only for issues located in specific
  text, not for whole-artifact problems such as "no example given".
- **Suggested fix** is a concrete correction, required for slop and borderline.

## 6. Preference vs material failure
Ask: **"If this feature were changed, would the artifact serve its purpose better in a way the intended reader
would notice?"** If not, it is a preference, so do not tag it.

These are not failures by themselves:
- em dashes, "delve", formal tone, or lists and headings that fit the content;
- gradients and cards (in UI work);
- non-native grammar that does not block understanding;
- dialect;
- plain or simple language;
- humour where the channel allows it.

## 7. Checking claims, sources, functionality, safety
- **Citations:** resolve the DOI or URL and read the cited passage. If you cannot, record the citation as
  unverified, not fabricated, unless the record is a labelled synthetic case.
- **Statistics:** trace them to data or a source.
- **Functional claims** (in docs or reports): compare them with the supplied logs or code. Without logs, mark the
  claim unverified.
- **High-stakes content** (health, legal, finance, security): label what you can observe, such as missing limits
  or false guarantees. Never mark it "safe", and add a note recommending expert review.

## 8. Origin
`origin.label` is separate from the quality label, and its default is `unknown`. Use `verified_human`,
`verified_ai`, or `hybrid` only with evidence recorded in `origin.evidence`, for example a creator's statement,
a generation log, or a project record. Never infer origin from style or from a detector score.

## 9. Independent annotation, disagreement, adjudication
1. At least two annotators label the record **independently**, without seeing each other's labels. Use
   pseudonymous IDs such as `ann-k3`.
2. Each annotator's label is stored in `annotation.individual_labels`.
3. `annotation.disagreement` records the highest level of difference: `overall_label`, `severity_only`,
   `tags_only`, or `none`. The validator recomputes it.
4. **Adjudication:** a third person reads both rationales and decides the final label, or records it as
   `borderline` with both views in `notes` when the disagreement is reasonable. Set `label_source` to
   `human_adjudicated`.
5. Never average disagreement silently. Report agreement per release (for example Cohen's or Krippendorff's
   alpha on `overall`), with the number of items.
6. Single-annotator records stay `provisional` and must not be called gold.

## 10. Near-duplicate review
Run `tools/dataset/deduplicate.py`. It finds lexical near-duplicates (word 5-gram Jaccard of 0.6 or more). Also
check by hand for paraphrases of the same sample: same task, same facts, reworded. Put true near-duplicates in
the same `near_duplicate_group`, or keep only one. Never pad counts with variants.

## 11. Domain notes
- **assistant_response:** compare with the tool log. Claims of actions or tests need confirmation.
- **research_summary:** compare claim strength with the source's own wording and limitations.
- **marketing_copy:** check every feature and number against the product facts supplied.
- **workplace_deliverable:** check the elements the genre needs (owners, dates, risks, acceptance).
- **educational_content:** solve the quiz items yourself, and check that the level matches the learners.
- **technical_documentation:** check that the reader can complete the task from the text alone.

## 12. Calibration examples
The pilot pairs are useful calibration material, but their labels are unreviewed, so discuss them rather than
copying them. Useful pairs:

- `aislop-text-000001` and `aislop-text-000002`;
- `aislop-text-000011` and `aislop-text-000012`;
- `aislop-text-000032` (style features, not slop);
- `aislop-text-000033` (non-native writer, not slop);
- `aislop-text-000036` (insufficient context).
