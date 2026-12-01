# Community Lab: architecture (Phase 2, in progress)

**Status: started on 2026-12-01 by maintainer decision.** Phase 1 is not complete. Its blockers are human
annotators and real licensed texts, and the maintainer chose to start the Lab anyway. The Lab is the planned route
to collecting that data.

**Decisions (2026-12-01, §9):**
- **Hosted, not local.** A local server would need the maintainer's laptop on around the clock.
- **Database and sign-in: Supabase** (free plan).
- **App: Next.js (TypeScript) on Vercel's free Hobby plan.**
- **Google Drive was rejected.** It cannot enforce one vote per account, hide votes until a reviewer has voted, or
  control access per user.
- **Dataset export stays in Python.** A script reads approved records through the Supabase API and runs the
  existing validator, deduplicator and split builder unchanged.

Free-plan limits, checked on supabase.com/pricing on 2026-12-01:
- 2 active projects per account;
- 500 MB database per project;
- 50,000 monthly active users;
- free projects are paused after 1 week of inactivity.

Vercel Hobby is free, with monthly usage caps (checked 2026-12-02: 100 GB data transfer, 1,000,000 function invocations). Whether Hobby restricts commercial use could not be confirmed from the Hobby plan page or the fair-use page, which I read on 2026-12-02. Read Vercel's Terms of Service (fair use section) before launch. The Lab is an open, non-commercial project, but that is a judgement, not a checked rule.

## 1. What exists today (audited 2026-11-30, commit `56ef285`, CI green)
| Part | Technology | Reusable for the Lab? |
|---|---|---|
| Dataset schema 0.2.0 (`data/schema/record.schema.json`): origin separate from quality; multi-label tags, severity, evidence, spans, suggested fix; `individual_labels` and `disagreement`; rights metadata | JSON Schema | **Yes:** every approved Lab record is exported in this format |
| Validator, deduplicator, group-aware splits, reports (`tools/dataset/`) | Python 3, standard library only | **Yes:** the export step calls them unchanged |
| Tag taxonomy (`data/schema/taxonomy.json`) and knowledge base (`knowledge-base/`) | JSON | **Yes:** the Label form's problem categories come from `taxonomy.json` tags; no second taxonomy |
| Annotation guide (`data/ANNOTATION_GUIDE.md`) | Markdown | **Yes:** linked from the Label page; it is the rulebook reviewers follow |
| Agent Skill, evals, notebook | Markdown, Python | Not used by the Lab |
| Web server, database, authentication, frontend | **None** | Must be added |

There is no existing web stack to reuse. The only architectural constraint is that the data pipeline is Python.

## 2. Stack decision

### Considered first: Django, with server-rendered templates (not chosen; it needs an always-on server)
| Need | Provided by | Custom code needed |
|---|---|---|
| Accounts, sessions, password hashing, permissions | `django.contrib.auth` | None |
| Database access and migrations | Django ORM; SQLite locally, PostgreSQL when deployed | None |
| CSRF protection, XSS auto-escaping in templates, clickjacking headers | Django defaults | None |
| Form validation | Django forms | Field definitions only |
| Moderation and adjudication screens | `django.contrib.admin`, with restricted staff permissions | Admin configuration only |
| Rate limiting | `django-ratelimit` (decorator; uses Django's cache) | None |
| Dataset export and validation | Imports `tools/dataset/*.py` directly, in the same language | A small export command |

**Why this stack:**
- The existing validator and split builder are Python, so the Lab exports through them directly. Nothing has to be
  reimplemented in a second language.
- Django's admin covers moderation and adjudication without building a custom dashboard.
- Server-rendered HTML with no JavaScript framework keeps forms accessible and the code readable for new contributors.

**New dependencies:**

| Dependency | Status | Notes |
|---|---|---|
| `Django` | Required | 6.1.3 is on PyPI as of 2026-11-30; the supported Python version must be confirmed at install |
| `django-ratelimit` | Required | Maintenance and license to be checked at install, and recorded in this file |
| `psycopg` | Deployment only | Not needed for SQLite |

### Chosen: Next.js + Supabase
This is the maintainer's stack in other projects. It gives hosted auth and Postgres with Row Level Security. It
was rejected for this repository for three reasons:

- validation would have to be rewritten in TypeScript, or the app would have to call Python;
- security would depend on getting RLS policies right on every table;
- moderation tooling would need building.

It is a reasonable choice if the maintainer prefers a hosted backend. That is the decision requested in §9.

### Not planned (avoiding over-engineering)
- No SPA framework, GraphQL, microservices, message queue, or event bus.
- No custom auth, cryptography, ORM, or validation framework.
- No reputation scores, reviewer leaderboards, or reward for agreeing with the majority.
- No identity verification beyond an account.
- No file uploads in v1. Text only, pasted into a form.
- No URL fetching. A source URL is stored as text and shown as an inert link. This avoids SSRF.

## 3. Data model
Five separate tables keep submissions, opinions, aggregates, decisions, and releases apart, as the brief requires.

| Model | Key fields | Rules |
|---|---|---|
| `Submission` | content, domain, subdomain, purpose, task_context, source_url, source_license, permission_basis, submitter_reason, `consent_public_display`, `consent_dataset_use`, `rights_confirmation` (owns the content / it is CC-licensed / public domain / quote with permission), status, created_by, withdrawn_at | Content immutable after the first annotation. Both consent checkboxes are required to submit. Only the submitter or staff can withdraw. The submitter cannot annotate their own submission |
| `Annotation` | submission, annotator, overall (`slop` / `not_slop` / `borderline` / `insufficient_context` / `out_of_scope`), severity, issue_tags (validated against `taxonomy.json`), rationale, evidence quotes (validated as substrings of the content), suggested_fix, confidence, updated_at | Unique per (submission, annotator). Server-side validation reuses the rules in `tools/dataset/validate_dataset.py` (`severity_label_issues`, substring checks) |
| `AnnotationRevision` | annotation, previous values (JSON), changed_at | Written on every change. Votes are never overwritten without history |
| `Adjudication` | submission, adjudicator (staff), final labels, decision (approve / reject / needs-more-votes), notes, decided_at | Required for APPROVED. Aggregates never become final labels automatically |
| `DatasetRelease` | version, created_at, record ids, file hashes, validator output | Immutable once written. A new record goes into the next version only |
| `ModerationReport`, `AuditLog` | reporter, target, reason, action, actor, timestamp | All staff actions and state changes are logged |

The submitter's "Slop / Not slop" decision options from the brief map to the existing `overall` labels. The existing
`borderline` label is kept, so as not to create an incompatible second system.

## 4. Consensus policy v1 (simple, documented, configurable)
**Definitions:**
- An **eligible vote** is a non-withdrawn annotation by an active account that is not the submitter's, with a
  rationale of at least 8 words. The 8-word minimum is the same rule the dataset validator applies.
- **Top share** is the count of the most common `overall` label divided by the number of eligible votes.
- **Margin** is the top label's count minus the second label's count.

| Setting (defaults) | Value |
|---|---|
| `MIN_VOTES` | 5 |
| `CONSENSUS_SHARE` | 0.75 |
| `CONSENSUS_MARGIN` | 3 |
| `DISPUTE_SHARE` | 0.60 (below this, with enough votes, the record is disputed) |
| `MAX_VOTES_BEFORE_REVIEW` | 15 |
| `MIN_EVIDENCE_VOTES` | 2 of the agreeing votes must include an evidence quote (for `slop` and `borderline`) |

**State rules, evaluated on every vote:**
1. Fewer than `MIN_VOTES` eligible votes → **COLLECTING**, or **INSUFFICIENT_VOTES** if 30 days pass.
2. Top share ≥ 0.75, margin ≥ 3, and the evidence minimum met → **CONSENSUS_CANDIDATE**.
3. Top share < 0.60 → **DISPUTED**.
4. Otherwise, keep **COLLECTING** until `MAX_VOTES_BEFORE_REVIEW`. At that point the record becomes **DISPUTED**.
5. CONSENSUS_CANDIDATE and DISPUTED both go to **UNDER_REVIEW** for staff adjudication. Only an adjudicator can set
   **APPROVED** or **REJECTED**. **WITHDRAWN** is set by the submitter or staff, at any time before release.

Worked cases (these become unit tests):

| Votes | Result | Why |
|---|---|---|
| 100 slop / 99 not_slop | DISPUTED | top share 0.50 |
| 4 slop | COLLECTING | below MIN_VOTES |
| 5 slop / 0 other, 2 with evidence | CONSENSUS_CANDIDATE | share 1.0, margin 5 |
| 4 slop / 1 not_slop, 2 slop votes with evidence | CONSENSUS_CANDIDATE | share 0.80, margin 3, evidence minimum met |
| 4 slop / 1 not_slop, 1 slop vote with evidence | COLLECTING | share and margin met, but evidence minimum not met |
| 7 slop / 5 not_slop | DISPUTED | share 0.58 |
| 9 insufficient_context / 1 slop | CONSENSUS_CANDIDATE for `insufficient_context` | It can be approved only as non-publishable feedback, never as a training record |

Expertise weighting is **not** in v1. There is no evidence yet that it improves label quality here, and it adds a
trust system to maintain. It can be revisited when agreement data exists.

**Anti-bandwagon rule:** the distribution of votes is hidden from a reviewer until they have voted on that
submission, and from everyone until the record leaves COLLECTING. A reviewer can change their vote while the record is
COLLECTING. After that, changes need staff approval. Every change is kept in `AnnotationRevision`.

## 5. Manipulation and abuse safeguards (v1)
- Login is required to submit or annotate. Votes are validated and counted on the server, never trusted from the client.
- One annotation per account per submission, enforced by a database unique constraint.
- Rate limits: 10 submissions per day and 60 annotations per hour per account, plus a per-IP limit on signup and login.
- New accounts are eligible to vote after 24 hours. This reduces drive-by account creation without collecting
  identity data.
- Staff dashboard heuristics: many accounts from one IP, and accounts that only ever agree with each other. These
  are flags for human review, never automatic bans.
- Report buttons on submissions and annotations, plus withdrawal and takedown (see §7).
- Stored data: username, email, and a hashed password. No real names, phone numbers, or analytics.

## 6. Dataset integration
1. Submission
2. Annotations
3. Consensus state
4. UNDER_REVIEW
5. Adjudication = APPROVED
6. Permission check: `consent_dataset_use` and a `rights_confirmation` that allows redistribution; otherwise
   "display only, never exported"
7. Secret and PII scan (the existing validator patterns), plus a staff check
8. Export command
9. Existing validator, dedupe, and splits
10. A new `data/releases/<version>/`

Mapping to schema 0.2.0:
- `annotation.individual_labels` holds the community annotations, with pseudonymous IDs such as `ann-<hash>`.
  Usernames are never exported.
- `disagreement` is computed by the existing function.
- `label_source` is `human_adjudicated`.
- `adjudication_status` is `adjudicated`.
- `synthetic_example` is false unless the submitter declares the content synthetic.
- `origin` is `unknown` unless evidence is given.

Release rules:
- A release folder is never modified. A new approval goes into the next version.
- Exports are reproducible from a database snapshot and a fixed seed.

## 7. Privacy, licensing, takedown
- The submit page warns against personal data, confidential business information, passwords, keys, and private
  conversations. The server runs the existing secret and PII patterns, rejects clear secrets, and flags possible
  PII for staff.
- Submitting does not imply copyright. The submitter states the rights basis. Content without redistribution rights
  can be shown on the site to signed-in reviewers, but it is never exported or shown in the public explorer.
- Withdrawal hides the content immediately and excludes it from future releases. Past releases are amended only by
  a documented takedown that publishes a new version.
- The public explorer shows only APPROVED, exportable records, or a permitted excerpt.

## 8. UI
Three pages, plus the account pages Django provides.

1. **Submit:** a single form with plain labels, required consent checkboxes, a visible privacy warning, and errors
   shown next to each field.
2. **Label:**
   - one submission at a time, showing its context, task, and content;
   - the decision radio group, tags from `taxonomy.json`, severity, rationale, evidence quote, suggested fix, and confidence;
   - a link to the annotation guide;
   - no vote counts before the reviewer votes.
3. **Dataset Explorer** (built; public reads go only through the `explorer()` database function, which returns a fixed set of columns and never an account id or private note):
   - a paginated, filterable table (domain, label, status, tag, version);
   - each record shows its vote distribution, agreement, disagreement level, and adjudication note.

Design: semantic HTML, one stylesheet, no gradients or decorative animation. Pages must be keyboard-operable with
visible focus, and responsive at 320px.

## 9. Decisions (made 2026-12-01)
1. **Stack:** Next.js + Supabase. The risk noted above stays: security depends on correct Row Level Security on every
   table. Each policy gets a test.
2. **Sign-in:** Supabase Auth, email and password. No GitHub OAuth app is needed.
3. **Hosting:** Vercel Hobby for the app and Supabase Free for the data. The maintainer creates both accounts and
   enters all keys. Only the public anon key and URL go in the app; the service-role key never leaves the
   maintainer's environment or the export script's secrets.

## 10. Implementation stages
Each stage is its own commit, with tests. The app lives in `community-lab/`, and the database schema in
`community-lab/supabase/migrations/`. Status on 2026-12-02: stages 1 to 6 are built and tested without a real
Supabase project; nothing has run against one.

1. Next.js skeleton, the Supabase schema (tables, constraints, Row Level Security) and a CI job. Done.
2. Consensus module: a pure TypeScript function, with the worked cases in §4 as tests. The state is computed from
   the stored annotations on the server, not stored separately, so it cannot drift out of sync. Done.
3. Sign-in, Submit and Label pages with server-side validation. Tags come from `data/schema/taxonomy.json`. Done, with
   a game layer (ranks, streak, badges) that never rewards agreement.
4. Explorer, through a column-limited database function. Done.
5. Python export script: Supabase to `data/releases/<version>/`, through the existing validator. Done. Tracing it
   showed that adjudication had to record full final labels, so migration 3 added that.
6. Staff adjudication and moderation pages. Done (migration 4 adds the queue and report functions).
7. Deployment documentation. The maintainer creates the Supabase and Vercel projects. See `community-lab/DEPLOY.md`.
