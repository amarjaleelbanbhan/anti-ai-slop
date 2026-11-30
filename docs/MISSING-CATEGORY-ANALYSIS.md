# Missing-category analysis (2026-11-30)

The question: what does the initial scope (categories A–N in `knowledge-base/categories.json`) miss, which
categories are too broad, and what evidence supports each addition?

Each finding below is labelled:

- **[Research]** a study, opened at the source;
- **[Primary record]** a court decision, policy page, or maintainer statement;
- **[Survey]** a self-reported survey, possibly vendor-sponsored;
- **[Proposed]** this project's own proposal, with no external evidence yet.

Source IDs refer to `sources/source-register.csv`.

## 1. New category added
**O. Open-source maintenance and contribution**

- **[Primary record, S22]** curl's maintainer reported that the share of security reports confirmed as real fell
  from over 15% before 2025 to below 5%, attributed it to AI-generated junk reports from the second half of 2024,
  and ended the bug bounty on 2026-01-31.
- This harm (unverified reports and contributions that shift work to volunteers) does not fit "software code"
  (C), because the defect is in the report or the process, not in the project's code.
- Patterns added: `OSS-001`, `OSS-002`. `COD-002` (hallucinated packages) is linked here as a supply-chain risk.

## 2. New patterns inside existing categories
| Pattern | Category | Evidence |
|---|---|---|
| `RES-003` nonsense "fingerprint" phrases / paper-mill text | B | [Primary record / journalism, S33] 78 papers in one journal flagged for one phrase |
| `RES-004` peer review that does not engage | B | [Research, S24] 6.5–16.9% of review text at four AI conferences estimated LLM-modified, more near deadlines |
| `WRT-004` unreviewed bulk machine translation | A, K | [Research, S25] low-quality multi-way MT is a large fraction of web text in lower-resource languages |
| `DAT-003` recursive training on generated data | M | [Research, S26] "model collapse" in experimental settings |
| `AGT-003` following instructions in untrusted content | L | [Industry standard, S31] OWASP LLM01:2025 indirect prompt injection |
| `AGT-004` loops and purposeless tool calls | L | [Proposed] |
| `HSK-001` fabricated legal authority | N | [Primary record, S28] Mata v. Avianca sanctions |
| `HSK-002` deployed assistant contradicts its own policy | N | [Primary record, S29] Moffatt v. Air Canada (not binding precedent) |
| `HSK-003` directive advice without limits | N | [Proposed] |
| `SOC-001` synthetic engagement bait | E, K | [Research, S27] 125 Facebook Pages; one post ~40M views |
| `SOC-002` unreviewed LLM text in knowledge commons | K | [Primary record, S30] Wikipedia speedy-deletion criterion G15 |
| `WRK-003` deliverables that shift work to the recipient | I | [Survey, S32] self-reported, vendor-sponsored |
| `DOC-001`, `DOC-002` docs for non-existent features; unsupported benchmarks | H | [Proposed]; the plugin rule set S18 covers the second |
| `EDU-002` work the author cannot explain | J | [Proposed]; low confidence because of false-positive risk (S16) |
| `MKT-002` fabricated market research or projections | I | [Proposed] |
| `MED-003` voice cloning without consent | G | [Proposed]; incident leads in S19/S20 not verified |

## 3. Duplicates avoided
- Package hallucination / "slopsquatting" was already `COD-002`. The study (S23: at least 5.2% for commercial
  models and 21.7% for open-source models) was added as evidence instead of creating a new pattern.
- "Fake reviews and testimonials" (K) is `MKT-001`, not a separate social pattern.

## 4. Categories that are too broad, and how they were split
| Broad category | Split into |
|---|---|
| "Fake news" | Synthetic media presented as documentary evidence (`MED-001`), engagement bait (`SOC-001`), and claims stronger than the evidence (`ACA-002`). Each needs a different check |
| "Hallucinated APIs and dependencies" | Non-existent API or flag (`COD-002`) versus documentation for features that do not exist (`DOC-001`) |
| "Unverified status reports" | Test claims (`TST-001`) versus claimed agent actions (`AGT-001`) |
| "Plagiarism and unoriginal synthesis" | Chain-of-summary reviews (`ACA-003`). Plagiarism itself needs source-matching tools and is **not** covered |

## 5. Items in the initial scope treated as preferences, not defects
These stay as low-confidence review prompts (`ACA-005`, `UIX-003`) or are not patterns at all. A false positive
here punishes legitimate work:

- unnecessary gradients;
- glassmorphism;
- card layouts;
- generic fonts;
- "generic AI art style";
- emotionless narration in contexts where it fits;
- em dashes and listed vocabulary.

Each is a finding only when it makes the work fail its purpose (see `TAXONOMY.md`, "Common false positives").

## 6. Still missing (needs evidence before adding)
Each is **[Proposed]** as an area to research. No pattern was added without evidence or a clear failure definition:

- AI-generated job applications and résumés with invented experience;
- AI search answers and summaries with unsupported claims (leads in S19/S20, unverified);
- AI-generated children's content (leads in S20, unverified);
- recipe, travel, and product-guide pages with untested instructions;
- accessibility: meaningless generated alt text and captions;
- non-English slop ecosystems (S20 lists this as under-measured).

Contributors can propose these through the **New category** issue template, with evidence.
