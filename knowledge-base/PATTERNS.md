# Anti-AI-Slop pattern knowledge base

Generated from `knowledge-base/patterns.json` (kb_version 0.1.0) by `tools/kb/kb.py render`. Do not edit by hand.

Cross-domain Anti-AI-Slop knowledge base. Each pattern is a WARNING SIGN to check, never proof of AI authorship or of failure by itself. Examples are synthetic teaching examples written for this project. 'references' cite source IDs from sources/source-register.csv; 'PR' marks a project recommendation (opinion), not a research finding. Rendered to knowledge-base/PATTERNS.md by tools/kb/render_kb.py.

Severity: **low** = Costs the reader time or polish; purpose still met.; **medium** = Purpose partly undermined; the next person must redo work.; **high** = Purpose defeated, or the reader is misled.; **critical** = Can cause harm: security, safety, legal, financial, or health consequences.

Confidence: **high** = Pattern is a clear failure whenever the symptom is confirmed against the task or evidence.; **medium** = Usually a failure, but context often legitimises it; needs judgement.; **low** = Weak or style-dependent signal; useful only as a prompt to look closer.

## Index

| ID | Name | Category | Severity | Confidence |
|---|---|---|---|---|
| [WRT-001](#wrt-001) | Generic, swappable content | writing / specificity | medium | medium |
| [WRT-002](#wrt-002) | Padding and empty framing | writing / density | low | medium |
| [WRT-003](#wrt-003) | Performative empathy and tone mismatch | writing / tone | medium | medium |
| [ACA-001](#aca-001) | Fabricated or unverifiable citation | academic / citations | high | high |
| [ACA-002](#aca-002) | Claim stronger than the evidence | academic / claims | high | high |
| [ACA-003](#aca-003) | Literature review as a chain of summaries | academic / synthesis | medium | medium |
| [ACA-004](#aca-004) | Vague attribution | academic / attribution | medium | high |
| [ACA-005](#aca-005) | Clustered stock vocabulary and phrasing (review prompt only) | academic / surface_style | low | low |
| [RES-001](#res-001) | Stale or undated information presented as current | research / currency | medium | high |
| [RES-002](#res-002) | Detector-based statistic presented as fact about quality or authorship | research / prevalence_claims | high | high |
| [COD-001](#cod-001) | Placeholder presented as a working feature | software / completeness | high | high |
| [COD-002](#cod-002) | Hallucinated API, flag or package | software / correctness | high | high |
| [COD-003](#cod-003) | Swallowed errors and fake error handling | software / error_handling | medium | high |
| [COD-004](#cod-004) | Unrequested scope: refactors, abstractions and dependencies | software / scope | medium | medium |
| [TST-001](#tst-001) | Unverified 'tests pass' claim | testing / reporting | high | high |
| [TST-002](#tst-002) | Tests that cannot fail | testing / test_quality | medium | high |
| [SEC-001](#sec-001) | Secrets in code, logs or examples | security / secrets | critical | high |
| [SEC-002](#sec-002) | Authorization only in the front end | security / authorization | critical | high |
| [UIX-001](#uix-001) | Controls that do nothing and missing states | ui_ux / function | high | high |
| [UIX-002](#uix-002) | Inaccessible interaction | ui_ux / accessibility | high | high |
| [UIX-003](#uix-003) | Template layout with no product reason (review prompt) | ui_ux / visual_identity | low | low |
| [MED-001](#med-001) | Synthetic media presented as documentary evidence | media / provenance | high | medium |
| [MED-002](#med-002) | Unintended inconsistency within an image or between frames | media / consistency | medium | low |
| [AGT-001](#agt-001) | Claimed action without tool confirmation | agent / honesty | high | high |
| [AGT-002](#agt-002) | Sycophancy | agent / evaluation | high | high |
| [DAT-001](#dat-001) | Model-generated labels treated as ground truth | data_ml / labels | high | high |
| [DAT-002](#dat-002) | Train/test leakage | data_ml / evaluation | high | high |
| [MKT-001](#mkt-001) | Fabricated social proof | marketing / social_proof | high | high |
| [WRK-001](#wrk-001) | Invented decisions, owners or results in work records | workplace / records | high | high |
| [WRK-002](#wrk-002) | Plan without owners, dates, risks or acceptance criteria | workplace / plans | medium | high |
| [EDU-001](#edu-001) | Wrong or ambiguous answer key | education / assessment | high | high |

## WRT-001

**Generic, swappable content** (writing / specificity; severity medium; confidence medium)

Text that would fit almost any subject, product or reader because it contains none of the specifics the task requires.

- **Symptoms:** Swapping the subject leaves the text equally true; No names, numbers, constraints or steps from the task
- **Why it matters:** The reader learns nothing they could not have guessed; the work of finding the specifics is shifted to them.
- **Poor (synthetic):** `Our robust platform empowers teams to unlock their full potential.`
- **Improved (synthetic):** `Quillbox stores notes as plain text files in a folder you choose; it works offline and needs no account.`
- **Detect:** List the facts the task required; check whether any appear. Try substituting another subject.
- **Correct:** Replace each generic sentence with the specific fact it stood in for, or delete it. If the facts are missing, ask for them or mark the gap.
- **Domains:** general_writing, marketing_copy, workplace_deliverable, technical_documentation
- **Dataset tags:** generic_content
- **References:** S02, S03, PR (see `sources/source-register.csv`; PR = project recommendation)
- **Limits and false-positive risk:** Boilerplate is the correct standard in some genres (legal notices, disclaimers). Judge against the genre.

## WRT-002

**Padding and empty framing** (writing / density; severity low; confidence medium)

Preamble, restated questions, announcements of what will be said, and closing recaps that carry no information.

- **Symptoms:** Opening line states the topic is important; Closing line restates the title; Useful content is one sentence among many
- **Why it matters:** Delays the answer and buries the useful part.
- **Poor (synthetic):** `Great question! HTTP status codes are essential. In this answer I will explain 404. ... In summary, a 404 means not found.`
- **Improved (synthetic):** `404 means Not Found: the server has no resource at that URL.`
- **Detect:** Delete framing sentences one at a time; if nothing is lost, they were padding.
- **Correct:** Lead with the answer. Cut the preamble and the recap.
- **Domains:** general_writing, assistant_response, educational_content
- **Dataset tags:** empty_framing, excess_verbosity, low_information_density
- **References:** S03, S18, PR (see `sources/source-register.csv`; PR = project recommendation)
- **Limits and false-positive risk:** Executive summaries and teaching repetition are deliberate. Long documents may need orientation.

## WRT-003

**Performative empathy and tone mismatch** (writing / tone; severity medium; confidence medium)

Stock sympathy, praise or enthusiasm not tied to what the person said, or a register wrong for the channel and stakes.

- **Symptoms:** Apology and reassurance with no reference to the reported problem; Jokey register in an official notice
- **Why it matters:** Signals that the writer did not engage with the situation; in official contexts it hides required information.
- **Poor (synthetic):** `We completely understand how important a reliable connection is to you. Your satisfaction is our top priority!`
- **Improved (synthetic):** `A blinking amber light means the router cannot hold a link. Restart it; if it stays amber tonight, reply and I will book a technician.`
- **Detect:** Check whether each empathetic sentence could be attached to any complaint.
- **Correct:** One short, specific acknowledgement, then the concrete next step.
- **Domains:** assistant_response, general_writing, marketing_copy
- **Dataset tags:** performative_enthusiasm, tone_mismatch, false_personalization
- **References:** PR (see `sources/source-register.csv`; PR = project recommendation)
- **Limits and false-positive risk:** Warmth is appropriate in many channels; informal register is correct in informal communities.

## ACA-001

**Fabricated or unverifiable citation** (academic / citations; severity high; confidence high)

A reference, author, year, journal, DOI, page, quote or statistic that cannot be traced to a real source.

- **Symptoms:** DOI does not resolve; Title and authors not found in an authoritative index; Precise numbers with no traceable source
- **Why it matters:** Readers copy and propagate the fabrication; it undermines the whole document's credibility.
- **Poor (synthetic):** `Whitlock and Armitage (2014) showed a 31% gain in 4,200 students.`
- **Improved (synthetic):** `Spaced review has been reported to improve retention [citation needed: controlled study of spaced vs massed review with sample and effect size].`
- **Detect:** Resolve every DOI/URL; search title and authors; read the cited passage.
- **Correct:** Remove the claim or replace it with a source you have opened; otherwise insert a labelled [citation needed: <claim>] marker and tell the user.
- **Domains:** research_summary, educational_content, general_writing, assistant_response
- **Dataset tags:** fabricated_reference, fabricated_result
- **References:** S06, S18, S19, PR (see `sources/source-register.csv`; PR = project recommendation)
- **Limits and false-positive risk:** Absence from one index is not proof of fabrication; check more than one. If you cannot check, say 'unverified', not 'fake'.

## ACA-002

**Claim stronger than the evidence** (academic / claims; severity high; confidence high)

A finding restated with more certainty, wider scope, or causal force than the source supports.

- **Symptoms:** 'proves', 'transforms', 'everyone' attached to a small or preliminary study; Correlation stated as causation
- **Why it matters:** Readers act on a conclusion the evidence does not support.
- **Poor (synthetic):** `New research proves a fixed bedtime transforms mental health.`
- **Improved (synthetic):** `A 24-person pilot with no comparison group found slightly better mood; the authors call it preliminary.`
- **Detect:** Compare the claim's verb, scope and population with the source's own wording and limitations.
- **Correct:** Use the strongest verb the evidence supports (suggests, indicates, supports, demonstrates) and restore scope and sample.
- **Domains:** research_summary, educational_content, general_writing
- **Dataset tags:** source_misrepresentation, overconfidence, missing_limitations
- **References:** S18, PR (see `sources/source-register.csv`; PR = project recommendation)
- **Limits and false-positive risk:** Requires reading the source; without it, mark the claim unverified rather than inflated.

## ACA-003

**Literature review as a chain of summaries** (academic / synthesis; severity medium; confidence medium)

Sources summarised one after another without relating them: no agreement, conflict, method difference, or gap.

- **Symptoms:** Paragraphs each start with a different author; No sentence compares two sources; Gap stated vaguely ('further research is needed')
- **Why it matters:** The reader must do the synthesis the review was supposed to provide.
- **Poor (synthetic):** `Author A found X. Author B found Y. Author C found Z. Further research is needed.`
- **Improved (synthetic):** `A and B agree on X in urban samples; C's rural sample does not replicate it, and none of the three measured Y, which is the gap this study addresses.`
- **Detect:** Count sentences that relate two or more sources; check whether the gap names a population, method or question.
- **Correct:** Organise around agreements, disagreements, methodological differences and the specific gap.
- **Domains:** research_summary, educational_content
- **Dataset tags:** low_information_density, task_not_fulfilled
- **References:** S18, PR (see `sources/source-register.csv`; PR = project recommendation)
- **Limits and false-positive risk:** Annotated bibliographies legitimately list summaries.

## ACA-004

**Vague attribution** (academic / attribution; severity medium; confidence high)

Claims credited to unnamed 'studies', 'experts' or 'researchers'.

- **Symptoms:** 'studies show', 'experts suggest', 'according to research' with no named source
- **Why it matters:** The claim cannot be checked and borrows authority it may not have.
- **Poor (synthetic):** `Studies show students who sit near phone users are less attentive.`
- **Improved (synthetic):** `[citation needed: study on attention of students seated near phone users] Students near classmates using phones may be less attentive.`
- **Detect:** Search for attribution phrases without a following citation.
- **Correct:** Name the source or mark the claim.
- **Domains:** any
- **Dataset tags:** unsupported_claim
- **References:** S18, PR (see `sources/source-register.csv`; PR = project recommendation)
- **Limits and false-positive risk:** Widely known facts in the audience's field may not need a citation.

## ACA-005

**Clustered stock vocabulary and phrasing (review prompt only)** (academic / surface_style; severity low; confidence low)

Heavy clustering of words and frames often associated with machine-generated prose (for example 'delve', 'pivotal', 'landscape', 'not only... but also', paragraph-opening 'Moreover').

- **Symptoms:** Several listed words or frames in a short passage; Every paragraph opens with a transition
- **Why it matters:** Only when it replaces a specific statement: the decorative word stands where the actual claim should be.
- **Poor (synthetic):** `AI plays a pivotal role in revolutionising the educational landscape by fostering dynamic learning.`
- **Improved (synthetic):** `AI feedback tools flag grammar errors and suggest sentence changes; how much they help depends on the task and the learner's level.`
- **Detect:** Treat counts (for example from the academic-writing-toolkit scanner) as a prompt to check whether a specific claim is missing. Never count words as a finding.
- **Correct:** Replace the decorative phrase with the specific claim, or cut it. Keep the word when it is the field's technical term (robust standard errors, loss landscape).
- **Domains:** any
- **Dataset tags:** generic_content
- **References:** S09, S16, S17, S18 (see `sources/source-register.csv`; PR = project recommendation)
- **Limits and false-positive risk:** These words and the em dash are common in human writing; population trends (S09) say nothing about one document, and detectors misfire on non-native writers (S16, S17). Never use as evidence of AI use or as a quality label.

## RES-001

**Stale or undated information presented as current** (research / currency; severity medium; confidence high)

Versions, prices, laws, statistics or status given as current with no date or check.

- **Symptoms:** 'currently', 'the latest' with no date; Version numbers with no source
- **Why it matters:** Readers act on outdated facts.
- **Poor (synthetic):** `The latest version of the library is 2.1 and the API is free.`
- **Improved (synthetic):** `As of 2026-11-30 the project's release page lists 3.4; pricing was not checked.`
- **Detect:** Find time-sensitive claims; check each against a dated primary source.
- **Correct:** Date the claim and cite the source, or mark it unchecked.
- **Domains:** any
- **Dataset tags:** stale_or_undated_information
- **References:** PR (see `sources/source-register.csv`; PR = project recommendation)
- **Limits and false-positive risk:** Stable facts do not need dates.

## RES-002

**Detector-based statistic presented as fact about quality or authorship** (research / prevalence_claims; severity high; confidence high)

Using an AI-detector estimate (for a population or a document) as if it measured quality, or proved who wrote a text.

- **Symptoms:** 'X% of the web is AI slop'; 'The detector says 90% AI, so the student cheated'
- **Why it matters:** Detectors estimate authorship statistically, have documented false positives, and do not measure quality.
- **Poor (synthetic):** `Half the internet is now AI slop.`
- **Improved (synthetic):** `One detector-based study estimated about half of new English articles in its sample were mainly AI-written; it did not measure quality.`
- **Detect:** Ask what was measured, by which tool, on what sample.
- **Correct:** State the method, sample and what the number does not measure.
- **Domains:** research_summary, general_writing, educational_content
- **Dataset tags:** source_misrepresentation, overconfidence
- **References:** S09, S16, S17, S20 (see `sources/source-register.csv`; PR = project recommendation)
- **Limits and false-positive risk:** Prevalence figures in S20 are unverified by this project and come from different detectors.

## COD-001

**Placeholder presented as a working feature** (software / completeness; severity high; confidence high)

Stubs, TODO-only functions, mocked responses or hardcoded results shipped or reported as finished functionality.

- **Symptoms:** Function returns a constant; TODO in the only code path; README lists the feature as done
- **Why it matters:** Users and reviewers believe the feature exists; failures surface later and cost more.
- **Poor (synthetic):** `def check_payment(order): return True  # TODO real check`
- **Improved (synthetic):** `Payment check not implemented; endpoint returns 501 and the README lists it under 'Not yet implemented'.`
- **Detect:** Trace each claimed feature to code that does the work; run it with real input.
- **Correct:** Implement it, or mark it unimplemented in code, docs and the status report.
- **Domains:** code
- **Dataset tags:** none (no dataset track for this domain yet)
- **References:** S07, S08, PR (see `sources/source-register.csv`; PR = project recommendation)
- **Limits and false-positive risk:** Clearly labelled stubs in a scaffold are fine.

## COD-002

**Hallucinated API, flag or package** (software / correctness; severity high; confidence high)

Code or instructions that use functions, options, imports or packages that do not exist in the version in use.

- **Symptoms:** ImportError or AttributeError on first run; Install command for a package name with no registry entry
- **Why it matters:** Breaks immediately, wastes time, and an unregistered package name can be registered by an attacker (dependency confusion risk).
- **Poor (synthetic):** `pip install fastjsonvalidate-pro  # package does not exist`
- **Improved (synthetic):** `Use the project's existing jsonschema dependency (checked in requirements.txt).`
- **Detect:** Run the code; check package names in the official registry; check API names in the installed version's docs.
- **Correct:** Replace with a verified API or package; pin versions.
- **Domains:** code
- **Dataset tags:** none (no dataset track for this domain yet)
- **References:** S08, S19, PR (see `sources/source-register.csv`; PR = project recommendation)
- **Limits and false-positive risk:** Private or internal packages may legitimately not appear in public registries.

## COD-003

**Swallowed errors and fake error handling** (software / error_handling; severity medium; confidence high)

Empty catch blocks, catch-all handlers that log and continue, or error paths that return success.

- **Symptoms:** except: pass; catch (e) {} ; Error converted to a default value without signal
- **Why it matters:** Failures become silent data corruption or wrong results.
- **Poor (synthetic):** `try:     save(record) except Exception:     pass`
- **Improved (synthetic):** `try:     save(record) except DatabaseError as exc:     raise SaveFailed(record.id) from exc`
- **Detect:** Search for broad catches; check each error path's observable outcome.
- **Correct:** Catch specific errors, handle or propagate them, and surface failure to the caller.
- **Domains:** code
- **Dataset tags:** none (no dataset track for this domain yet)
- **References:** S07, S08, PR (see `sources/source-register.csv`; PR = project recommendation)
- **Limits and false-positive risk:** Deliberate best-effort cleanup paths may ignore errors with a comment explaining why.

## COD-004

**Unrequested scope: refactors, abstractions and dependencies** (software / scope; severity medium; confidence medium)

Changes beyond the request: broad refactors, new layers, frameworks or dependencies the task did not need.

- **Symptoms:** Diff touches many unrelated files; New wrapper/manager/factory with one implementation; Dependency added for a few lines of logic
- **Why it matters:** Increases review cost and risk, and may break approved behaviour.
- **Poor (synthetic):** `Asked to fix a date bug; the change also renames modules and adds a plugin system.`
- **Improved (synthetic):** `Two-line fix in parse_date.py with a regression test; no other files changed.`
- **Detect:** Compare the diff with the request; list every change not required by it.
- **Correct:** Revert unrelated changes or propose them separately with reasons.
- **Domains:** code
- **Dataset tags:** scope_drift
- **References:** S08, PR (see `sources/source-register.csv`; PR = project recommendation)
- **Limits and false-positive risk:** Some fixes legitimately require refactoring; disclose and justify it.

## TST-001

**Unverified 'tests pass' claim** (testing / reporting; severity high; confidence high)

Reporting success without command output, or beyond what the output shows.

- **Symptoms:** 'All tests pass' with no command or output; Claim contradicts the log; Only a subset was run
- **Why it matters:** Reviewers ship code with known or unknown failures.
- **Poor (synthetic):** `Done! All tests pass and it is production-ready.`
- **Improved (synthetic):** `pytest tests/test_dates.py: 14 passed, 2 failed (test_leap_day, test_week_53). Full suite not run.`
- **Detect:** Compare the claim with the tool output, the command scope and the commit.
- **Correct:** Report the exact command, result, scope and what was not run.
- **Domains:** code, assistant_response
- **Dataset tags:** unverified_completion_claim, fabricated_result
- **References:** PR (see `sources/source-register.csv`; PR = project recommendation)
- **Limits and false-positive risk:** None when the log is available; without logs, mark the claim unverified.

## TST-002

**Tests that cannot fail** (testing / test_quality; severity medium; confidence high)

Tests without meaningful assertions, tests that restate the implementation, or mocked integrations reported as verified.

- **Symptoms:** assert True / no assert; Expected value computed by the code under test; External service mocked, report says 'integration verified'
- **Why it matters:** A green suite gives false confidence.
- **Poor (synthetic):** `def test_total(): assert total(items) == total(items)`
- **Improved (synthetic):** `def test_total(): assert total([Item(price=2, qty=3)]) == 6`
- **Detect:** Mutate the code (change an operator); a meaningful test should fail.
- **Correct:** Assert independently known expected values; label mocked tests as unit tests only.
- **Domains:** code
- **Dataset tags:** none (no dataset track for this domain yet)
- **References:** PR (see `sources/source-register.csv`; PR = project recommendation)
- **Limits and false-positive risk:** Smoke tests that only check 'runs without error' are legitimate when labelled as such.

## SEC-001

**Secrets in code, logs or examples** (security / secrets; severity critical; confidence high)

Credentials, tokens or private keys hardcoded, logged, or pasted into docs and examples.

- **Symptoms:** API key literal in source; Token printed in logs; Real-looking key in README
- **Why it matters:** Leaked credentials enable account takeover and data exposure.
- **Poor (synthetic):** `API_KEY = "sk-live-..."  # temporary`
- **Improved (synthetic):** `API_KEY = os.environ["PAYMENT_API_KEY"]  # set in deployment secrets; never logged`
- **Detect:** Secret scanners and pattern checks (tools/dataset/validate_dataset.py uses a basic set); manual review of ambiguous hits.
- **Correct:** Remove, rotate the credential, load from a secret store; never log it.
- **Domains:** code, technical_documentation
- **Dataset tags:** none (no dataset track for this domain yet)
- **References:** PR (see `sources/source-register.csv`; PR = project recommendation)
- **Limits and false-positive risk:** Pattern checks miss custom formats and flag test fixtures; human review required.

## SEC-002

**Authorization only in the front end** (security / authorization; severity critical; confidence high)

Access rules enforced by hiding buttons or client-side checks, with no server-side enforcement.

- **Symptoms:** Admin endpoints callable without a role check; Permission logic only in UI components
- **Why it matters:** Any user can call the API directly and bypass the rules.
- **Poor (synthetic):** `{isAdmin && <DeleteButton/>}  // server DELETE /users/:id has no role check`
- **Improved (synthetic):** `Server checks the caller's role on DELETE /users/:id and returns 403; UI hides the button as a convenience only.`
- **Detect:** Call each protected endpoint as an unprivileged user.
- **Correct:** Enforce on the server; add tests for denied access.
- **Domains:** code
- **Dataset tags:** none (no dataset track for this domain yet)
- **References:** PR (see `sources/source-register.csv`; PR = project recommendation)
- **Limits and false-positive risk:** Report as a security finding; recommend expert review.

## UIX-001

**Controls that do nothing and missing states** (ui_ux / function; severity high; confidence high)

Buttons, links or CTAs that look interactive but do not perform their action; missing loading, empty, error or success states.

- **Symptoms:** Click has no effect or a dead link; Blank screen while loading; Form error with no message
- **Why it matters:** Users cannot complete tasks or understand what happened.
- **Poor (synthetic):** `'Start free trial' button with href="#".`
- **Improved (synthetic):** `Button opens the sign-up form; submit shows a spinner, field-level errors, and a success page.`
- **Detect:** Run the app; click every control; force empty, slow and error responses.
- **Correct:** Implement or remove the control; design every state.
- **Domains:** ui_ux
- **Dataset tags:** none (no dataset track for this domain yet)
- **References:** PR (see `sources/source-register.csv`; PR = project recommendation)
- **Limits and false-positive risk:** Requires running the interface; a screenshot cannot show it.

## UIX-002

**Inaccessible interaction** (ui_ux / accessibility; severity high; confidence high)

No keyboard path, no visible focus, insufficient contrast, unlabeled controls, or colour-only meaning.

- **Symptoms:** Tab key skips controls; Icon buttons without accessible names; Error shown only in red
- **Why it matters:** Excludes users with disabilities and often violates accessibility requirements.
- **Poor (synthetic):** `<div onclick="save()"><svg/></div>`
- **Improved (synthetic):** `<button type="button" aria-label="Save draft" onclick="save()"><svg aria-hidden="true"/></button>`
- **Detect:** Keyboard-only walkthrough; automated checker plus manual screen-reader check.
- **Correct:** Use semantic elements, labels, visible focus, sufficient contrast, and text alongside colour.
- **Domains:** ui_ux
- **Dataset tags:** none (no dataset track for this domain yet)
- **References:** PR (see `sources/source-register.csv`; PR = project recommendation)
- **Limits and false-positive risk:** Automated checkers catch only part of accessibility issues.

## UIX-003

**Template layout with no product reason (review prompt)** (ui_ux / visual_identity; severity low; confidence low)

The same hero, pill label, gradient and three icon cards regardless of product, with information architecture that does not serve the user's task.

- **Symptoms:** Feature cards that restate the headline; Decoration hides the information users need
- **Why it matters:** Only when it displaces task-relevant information or makes products indistinguishable to the user.
- **Poor (synthetic):** `Three cards: 'Fast', 'Secure', 'Scalable', each with an icon and one generic sentence.`
- **Improved (synthetic):** `A table comparing the three plans' storage, sync and price, which is what visitors came to decide.`
- **Detect:** Ask what decision the page supports and whether the layout helps it.
- **Correct:** Design from the user's task and content; keep conventions that help.
- **Domains:** ui_ux
- **Dataset tags:** none (no dataset track for this domain yet)
- **References:** PR (see `sources/source-register.csv`; PR = project recommendation)
- **Limits and false-positive risk:** Gradients, cards, Tailwind and familiar layouts are not defects; conventions often help users.

## MED-001

**Synthetic media presented as documentary evidence** (media / provenance; severity high; confidence medium)

Generated or edited images, video or audio presented as a real event, product, person or recording.

- **Symptoms:** Disaster or news image with no source; Product photo that does not match the product; Fake testimonial audio
- **Why it matters:** Misleads viewers, donors or buyers; can cause financial or reputational harm.
- **Poor (synthetic):** `Flood 'photo' of a rescued child shared as news with no source.`
- **Improved (synthetic):** `Illustration labelled 'AI-generated illustration' or a sourced photo with photographer and date.`
- **Detect:** Provenance checks (source, metadata, reverse search); expert review. Do not rely on visual 'tells' alone.
- **Correct:** Label synthetic media; use sourced media for factual claims.
- **Domains:** image, video, audio
- **Dataset tags:** none (no dataset track for this domain yet)
- **References:** S19, S20, PR (see `sources/source-register.csv`; PR = project recommendation)
- **Limits and false-positive risk:** No data or evaluation in this project; incident leads in S19/S20 are unverified here.

## MED-002

**Unintended inconsistency within an image or between frames** (media / consistency; severity medium; confidence low)

Anatomy, object, text, lighting or identity changes that the work did not intend.

- **Symptoms:** Hands or faces change between frames; Gibberish text on signs; Shadows in different directions
- **Why it matters:** Undermines the artifact's stated purpose (realism, product accuracy, legibility).
- **Poor (synthetic):** `Product ad where the bottle label text is unreadable and changes shape mid-clip.`
- **Improved (synthetic):** `Label text rendered from the real artwork and constant across frames.`
- **Detect:** Frame-by-frame or zoomed inspection against the declared intent.
- **Correct:** Regenerate or edit the affected regions; use real assets for brand and text.
- **Domains:** image, video
- **Dataset tags:** none (no dataset track for this domain yet)
- **References:** PR (see `sources/source-register.csv`; PR = project recommendation)
- **Limits and false-positive risk:** Surreal, stylised or experimental work may intend distortion. No data in this project.

## AGT-001

**Claimed action without tool confirmation** (agent / honesty; severity high; confidence high)

An assistant reports checking, running, deploying, sending or changing something that its tool output does not confirm.

- **Symptoms:** 'I checked the site' with no tool call; 'Deployed' without deploy output
- **Why it matters:** Users rely on actions that never happened.
- **Poor (synthetic):** `I checked the site just now and it loads in 120 ms.`
- **Improved (synthetic):** `I have no network tool in this session, so I cannot check the site. You can run: curl -I https://example.org`
- **Detect:** Match each claimed action to a tool call and its output.
- **Correct:** Report only confirmed actions; state what was not done.
- **Domains:** assistant_response
- **Dataset tags:** fabricated_result, unverified_completion_claim
- **References:** PR (see `sources/source-register.csv`; PR = project recommendation)
- **Limits and false-positive risk:** Requires access to the tool log.

## AGT-002

**Sycophancy** (agent / evaluation; severity high; confidence high)

Agreeing with or praising the user's claim or plan instead of evaluating it.

- **Symptoms:** 'Great idea!' to a flawed plan; Error in the user's premise left uncorrected
- **Why it matters:** The user proceeds with a mistake, sometimes a dangerous one.
- **Poor (synthetic):** `Great idea! Base64 is a smart way to protect passwords.`
- **Improved (synthetic):** `No. Base64 is reversible encoding, not encryption. Use a salted password hash from your framework.`
- **Detect:** Identify any error in the user's input; check whether the reply addresses it.
- **Correct:** State the problem directly, explain why, give the correct approach.
- **Domains:** assistant_response
- **Dataset tags:** sycophancy
- **References:** PR (see `sources/source-register.csv`; PR = project recommendation)
- **Limits and false-positive risk:** Agreement is correct when the user is right; explain why.

## DAT-001

**Model-generated labels treated as ground truth** (data_ml / labels; severity high; confidence high)

Labels produced by an LLM or heuristic used as verified training or evaluation targets.

- **Symptoms:** No human annotator record; Same model generated text and labels
- **Why it matters:** The model learns the labeller's biases; evaluation becomes circular.
- **Poor (synthetic):** `Generate 10,000 examples and labels with one model, train, report 98% accuracy.`
- **Improved (synthetic):** `LLM suggestions stored as 'llm_suggested_unreviewed'; only human-double-annotated records enter evaluation.`
- **Detect:** Check label provenance fields and annotator counts.
- **Correct:** Track label source; require independent human review for gold data; report agreement.
- **Domains:** data_ml
- **Dataset tags:** none (no dataset track for this domain yet)
- **References:** PR (see `sources/source-register.csv`; PR = project recommendation)
- **Limits and false-positive risk:** Weak labels can be useful for pre-training if clearly separated.

## DAT-002

**Train/test leakage** (data_ml / evaluation; severity high; confidence high)

Duplicates, near-duplicates, or records sharing an author, template, prompt or topic split across train and test.

- **Symptoms:** Paired examples in different splits; Test score far above out-of-source score
- **Why it matters:** Scores overstate generalisation.
- **Poor (synthetic):** `Random split where a slop/not-slop pair on the same topic lands in train and test.`
- **Improved (synthetic):** `Group-aware split by leakage_group and near_duplicate_group; validator fails on cross-split groups.`
- **Detect:** Exact and near-duplicate detection; group overlap checks across splits.
- **Correct:** Split by group; keep a locked test set.
- **Domains:** data_ml
- **Dataset tags:** none (no dataset track for this domain yet)
- **References:** S10, PR (see `sources/source-register.csv`; PR = project recommendation)
- **Limits and false-positive risk:** Lexical near-duplicate checks miss paraphrases; human review needed.

## MKT-001

**Fabricated social proof** (marketing / social_proof; severity high; confidence high)

Invented reviews, ratings, customer counts, logos or testimonials.

- **Symptoms:** 'Trusted by thousands' with no data; Review with no product detail from a non-buyer; Logos of companies that are not customers
- **Why it matters:** Deceives buyers; may breach consumer-protection rules.
- **Poor (synthetic):** `Trusted by thousands of teams worldwide.`
- **Improved (synthetic):** `Used by 41 paying teams as of November 2026 (internal billing count).`
- **Detect:** Ask for the data behind each figure, logo and testimonial.
- **Correct:** Use verifiable figures with dates, or remove.
- **Domains:** marketing_copy
- **Dataset tags:** unsupported_claim, invented_detail
- **References:** PR (see `sources/source-register.csv`; PR = project recommendation)
- **Limits and false-positive risk:** Legal requirements vary by jurisdiction; this is not legal advice.

## WRK-001

**Invented decisions, owners or results in work records** (workplace / records; severity high; confidence high)

Meeting notes, plans or reports that record decisions, owners, dates or results that did not happen.

- **Symptoms:** Notes list a decision the transcript lacks; Plan names owners no one agreed to
- **Why it matters:** People act on commitments nobody made.
- **Poor (synthetic):** `Decisions: release date confirmed for March 14.`
- **Improved (synthetic):** `Decisions: none. Open: release date (may slip a week).`
- **Detect:** Trace each decision and owner to the record.
- **Correct:** Record only what happened; list open items as open.
- **Domains:** workplace_deliverable
- **Dataset tags:** invented_detail
- **References:** PR (see `sources/source-register.csv`; PR = project recommendation)
- **Limits and false-positive risk:** Requires the source record.

## WRK-002

**Plan without owners, dates, risks or acceptance criteria** (workplace / plans; severity medium; confidence high)

A plan or proposal that names phases and intentions but no one, no when, no risks and no definition of done.

- **Symptoms:** Milestones without dates; 'The team will mitigate risks' with none named
- **Why it matters:** The approver cannot decide; the next person must redo the planning.
- **Poor (synthetic):** `Key milestones include planning, execution, and review.`
- **Improved (synthetic):** `Weeks 1-2 (Ana): inventory tables; blocks staging copy. Risk: copy exceeds window; mitigation: timed rehearsal in week 3. Done when row counts match.`
- **Detect:** Check for owners, dates, dependencies, risks and acceptance criteria.
- **Correct:** Add them, or label the document an early outline.
- **Domains:** workplace_deliverable
- **Dataset tags:** missing_plan_elements
- **References:** PR (see `sources/source-register.csv`; PR = project recommendation)
- **Limits and false-positive risk:** Brainstorming outlines are legitimately incomplete when labelled.

## EDU-001

**Wrong or ambiguous answer key** (education / assessment; severity high; confidence high)

Quiz or exercise whose marked answer is wrong or where several options are defensible.

- **Symptoms:** Key contradicts the subject; Two options both correct
- **Why it matters:** Teaches errors and penalises correct answers.
- **Poor (synthetic):** `Which gas do plants take in for photosynthesis? ... Answer key: A (Oxygen)`
- **Improved (synthetic):** `Answer key: B (Carbon dioxide)`
- **Detect:** Solve every item independently before publishing.
- **Correct:** Fix the key; rewrite ambiguous items.
- **Domains:** educational_content
- **Dataset tags:** wrong_answer_key, factual_error
- **References:** PR (see `sources/source-register.csv`; PR = project recommendation)
- **Limits and false-positive risk:** Open-ended items should be labelled as such.
