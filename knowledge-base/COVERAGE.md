# Coverage matrix

Generated from `knowledge-base/categories.json` (categories_version 0.4.0) by `tools/kb/kb.py render`. Do not edit by hand.

Top-level AI slop categories and what the project actually has for each. Statuses describe implemented artifacts only: a category listed here is NOT supported for detection. Rendered to knowledge-base/COVERAGE.md by tools/kb/kb.py.

| ID | Category | KB patterns | Skill guidance | Dataset track | Dataset status | Detection | Origin |
|---|---|---|---|---|---|---|---|
| A | Writing and language | 12 | `writing.md`, `conversation.md` | text | pilot_synthetic | none | initial_scope |
| B | Academic and research | 9 | `academic-writing.md`, `research-and-citations.md`, `independent-review.md` | text | pilot_synthetic | rule_partial | initial_scope |
| C | Software engineering and code | 9 | `software-engineering.md`, `testing-and-security.md`, `independent-review.md` | code | none | none | initial_scope |
| D | UI/UX and product design | 3 | `ui-ux.md` | ui | none | none | initial_scope |
| E | Image and graphic design | 3 | `multimodal-content.md` | image | none | none | initial_scope |
| F | Video and animation | 2 | `multimodal-content.md` | video | none | none | initial_scope |
| G | Audio, voice and music | 2 | `multimodal-content.md` | audio | none | none | initial_scope |
| H | Documentation and technical writing | 3 | `technical-documentation.md` | text | pilot_synthetic | none | initial_scope |
| I | Business, marketing and workplace | 6 | `business-and-marketing.md`, `independent-review.md` | text | pilot_synthetic | none | initial_scope |
| J | Education and learning | 4 | `education.md`, `conversation.md` | text | pilot_synthetic | none | initial_scope |
| K | Social media, publishing and knowledge commons | 3 | `publishing-and-social.md` | text | pilot_synthetic | none | initial_scope |
| L | AI agents and automation | 24 | `agents-and-automation.md`, `conversation.md`, `independent-review.md` | text | pilot_synthetic | none | initial_scope |
| M | Data and machine learning | 3 | `data-and-ml.md` | none | none | none | initial_scope |
| N | Legal, health, financial and safety information | 3 | `high-stakes.md` | text | pilot_synthetic | none | initial_scope |
| O | Open-source maintenance and contribution | 3 | `open-source-contributions.md` | code | none | none | discovered_2026-11-30 |

Status meanings:

- dataset `pilot_synthetic`: Records exist only in the 42-record synthetic, unreviewed text pilot. Not usable for training.
- dataset `none`: No dataset records.
- detection `none`: No detector, rule module or model exists.
- detection `rule_partial`: A deterministic rule module checks one narrow aspect; the rest of the category has no detection. B: tools/checks/citations.py checks that cited DOIs, arXiv IDs and URLs exist (part of ACA-001). It does not check that a source supports a claim.

## Categories

### A. Writing and language

Generic, padded, repetitive or tone-mismatched prose; fake personalisation; content that does not answer the question; translation and terminology problems. Conversational length, literal output, language and tone.

- Patterns: [WRT-001](PATTERNS.md#wrt-001) (medium), [WRT-002](PATTERNS.md#wrt-002) (low), [WRT-003](PATTERNS.md#wrt-003) (medium), [WRT-004](PATTERNS.md#wrt-004) (high), [ACA-005](PATTERNS.md#aca-005) (low), [CNV-011](PATTERNS.md#cnv-011) (medium), [CNV-012](PATTERNS.md#cnv-012) (low), [CNV-013](PATTERNS.md#cnv-013) (high), [CNV-014](PATTERNS.md#cnv-014) (low), [CNV-017](PATTERNS.md#cnv-017) (high), [CNV-018](PATTERNS.md#cnv-018) (medium), [CNV-019](PATTERNS.md#cnv-019) (medium)

### B. Academic and research

Fabricated or misattributed citations, inflated findings, chain-of-summary reviews, paper-mill phrasing, generic peer review, stale claims. Unsupported novelty claims.

- Patterns: [ACA-001](PATTERNS.md#aca-001) (high), [ACA-002](PATTERNS.md#aca-002) (high), [ACA-003](PATTERNS.md#aca-003) (medium), [ACA-004](PATTERNS.md#aca-004) (medium), [RES-001](PATTERNS.md#res-001) (medium), [RES-002](PATTERNS.md#res-002) (high), [RES-003](PATTERNS.md#res-003) (high), [RES-004](PATTERNS.md#res-004) (medium), [RES-005](PATTERNS.md#res-005) (high)

### C. Software engineering and code

Placeholder or fake functionality, hallucinated APIs and packages, swallowed errors, scope creep, weak tests, secrets, broken authorisation. Duplicate builds without a fit check.

- Patterns: [COD-001](PATTERNS.md#cod-001) (high), [COD-002](PATTERNS.md#cod-002) (high), [COD-003](PATTERNS.md#cod-003) (medium), [COD-004](PATTERNS.md#cod-004) (medium), [TST-001](PATTERNS.md#tst-001) (high), [TST-002](PATTERNS.md#tst-002) (medium), [SEC-001](PATTERNS.md#sec-001) (critical), [SEC-002](PATTERNS.md#sec-002) (critical), [COD-005](PATTERNS.md#cod-005) (high)

### D. UI/UX and product design

Non-functional controls, missing states, inaccessible interaction, template layouts that displace task information.

- Patterns: [UIX-001](PATTERNS.md#uix-001) (high), [UIX-002](PATTERNS.md#uix-002) (high), [UIX-003](PATTERNS.md#uix-003) (low)

### E. Image and graphic design

Synthetic images presented as documentary evidence, unintended inconsistencies, engagement-bait imagery.

- Patterns: [MED-001](PATTERNS.md#med-001) (high), [MED-002](PATTERNS.md#med-002) (medium), [SOC-001](PATTERNS.md#soc-001) (high)

### F. Video and animation **(thin: fewer than 3 patterns)**

Temporal inconsistency, fake footage presented as real, mass-produced low-value video.

- Patterns: [MED-001](PATTERNS.md#med-001) (high), [MED-002](PATTERNS.md#med-002) (medium)

### G. Audio, voice and music **(thin: fewer than 3 patterns)**

Voice cloning without consent, synthetic recordings presented as real, mass-produced low-value audio.

- Patterns: [MED-003](PATTERNS.md#med-003) (critical), [MED-001](PATTERNS.md#med-001) (high)

### H. Documentation and technical writing

Docs for features that do not exist, unsupported benchmarks, outdated instructions, unverified status reports.

- Patterns: [DOC-001](PATTERNS.md#doc-001) (high), [DOC-002](PATTERNS.md#doc-002) (high), [TST-001](PATTERNS.md#tst-001) (high)

### I. Business, marketing and workplace

Fabricated social proof and projections, generic copy and proposals, plans without owners, deliverables that shift work to the recipient. Build decisions that overlook substitutes.

- Patterns: [MKT-001](PATTERNS.md#mkt-001) (high), [MKT-002](PATTERNS.md#mkt-002) (high), [WRK-001](PATTERNS.md#wrk-001) (high), [WRK-002](PATTERNS.md#wrk-002) (medium), [WRK-003](PATTERNS.md#wrk-003) (medium), [COD-005](PATTERNS.md#cod-005) (high)

### J. Education and learning

Wrong answer keys, explanations without worked examples, submitted work the author cannot explain. Practice boundaries and targeted explanations.

- Patterns: [EDU-001](PATTERNS.md#edu-001) (high), [EDU-002](PATTERNS.md#edu-002) (medium), [CNV-024](PATTERNS.md#cnv-024) (medium), [CNV-025](PATTERNS.md#cnv-025) (medium)

### K. Social media, publishing and knowledge commons

Engagement bait, unreviewed LLM text in wikis and Q&A, SEO pages that do not answer, bulk translated content.

- Patterns: [SOC-001](PATTERNS.md#soc-001) (high), [SOC-002](PATTERNS.md#soc-002) (high), [WRT-004](PATTERNS.md#wrt-004) (high)

### L. AI agents and automation

Claimed actions without confirmation, sycophancy, following injected instructions, loops and unchecked delegation. Multi-turn intent, corrections, task state, clarification, tool use and reporting. Agent consensus based on shared evidence.

- Patterns: [AGT-001](PATTERNS.md#agt-001) (high), [AGT-002](PATTERNS.md#agt-002) (high), [AGT-003](PATTERNS.md#agt-003) (critical), [AGT-004](PATTERNS.md#agt-004) (medium), [CNV-001](PATTERNS.md#cnv-001) (high), [CNV-002](PATTERNS.md#cnv-002) (medium), [CNV-003](PATTERNS.md#cnv-003) (high), [CNV-004](PATTERNS.md#cnv-004) (medium), [CNV-005](PATTERNS.md#cnv-005) (medium), [CNV-006](PATTERNS.md#cnv-006) (high), [CNV-007](PATTERNS.md#cnv-007) (high), [CNV-008](PATTERNS.md#cnv-008) (low), [CNV-009](PATTERNS.md#cnv-009) (medium), [CNV-010](PATTERNS.md#cnv-010) (high), [CNV-015](PATTERNS.md#cnv-015) (low), [CNV-016](PATTERNS.md#cnv-016) (medium), [CNV-020](PATTERNS.md#cnv-020) (medium), [CNV-021](PATTERNS.md#cnv-021) (high), [CNV-022](PATTERNS.md#cnv-022) (high), [CNV-023](PATTERNS.md#cnv-023) (high), [CNV-026](PATTERNS.md#cnv-026) (medium), [CNV-027](PATTERNS.md#cnv-027) (high), [CNV-028](PATTERNS.md#cnv-028) (high), [AGT-005](PATTERNS.md#agt-005) (high)

### M. Data and machine learning

Model labels as ground truth, leakage, recursive training on generated data.

- Patterns: [DAT-001](PATTERNS.md#dat-001) (high), [DAT-002](PATTERNS.md#dat-002) (high), [DAT-003](PATTERNS.md#dat-003) (high)

### N. Legal, health, financial and safety information

Fabricated legal authority, assistants contradicting policy, directive advice without limits.

- Patterns: [HSK-001](PATTERNS.md#hsk-001) (critical), [HSK-002](PATTERNS.md#hsk-002) (high), [HSK-003](PATTERNS.md#hsk-003) (critical)

### O. Open-source maintenance and contribution

Unverified AI-assisted bug and vulnerability reports, unreviewed contributions that shift work to maintainers, hallucinated dependencies.

- Patterns: [OSS-001](PATTERNS.md#oss-001) (high), [OSS-002](PATTERNS.md#oss-002) (medium), [COD-002](PATTERNS.md#cod-002) (high)

