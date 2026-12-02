# Community Lab (Phase 2, in progress)

A small web app for people to submit real texts with their permission, and for reviewers to label them
independently. Approved records go into the dataset through the existing Python validator. The design is in
[`docs/COMMUNITY-LAB-ARCHITECTURE.md`](../docs/COMMUNITY-LAB-ARCHITECTURE.md).

**Status: all 7 stages written. Nothing has been deployed or run against a real Supabase project.**

| Part | State |
|---|---|
| Database schema, constraints, Row Level Security, staff functions (`supabase/migrations/`) | Written and tested in PGlite, an in-process Postgres. **Not yet applied to a real Supabase project** |
| Consensus policy (`lib/consensus.ts`) | Written and tested on the design's worked cases |
| Sign-in, sign-up, sign-out; Submit page; My submissions (a submitter can withdraw a text); Case desk (review page with ranks, streak and badges) | Built. Forms, validation and the game layer are unit-tested. **Never run against a real Supabase project** |
| Explorer (`/explore`, public, approved records only, via the `explorer()` database function) | Built. Tested in PGlite; the page itself has only been build-checked |
| Staff pages (`/staff`: queue ordered by consensus state, case view with all votes, adjudication form, reports) and a report form on the Case desk | Built. Form parsing and queue ordering are unit-tested, and the database functions are tested in PGlite. The pages are build-checked only |
| Python export to `data/releases/` (`tools/lab/export_release.py`) | Built. Tested end to end through the existing dataset tools with fake rows; **never run against a real Supabase project** |
| Deployment | Instructions written in [`DEPLOY.md`](DEPLOY.md). **Not done**: the maintainer creates the Supabase and Vercel projects |

## Stack
- Next.js 16 on Vercel (Hobby, free).
- Supabase Free for Postgres and email/password sign-in.

Every rule is enforced in the database, because browsers talk to Supabase directly. Form validation in
`lib/validation.ts` only gives friendlier messages earlier; it is never the only check.

`next.config.ts` keeps classic dynamic rendering. `create-next-app` had turned on `cacheComponents`, but every page
here reads the signed-in user, so there is no static shell to cache.

## The game layer
`lib/progress.ts` gives reviewers a rank, a day streak and badges. It is computed only from a reviewer's own
annotations, and a test checks that the result is identical whether they voted `slop` or `not_slop`. Nothing rewards
agreeing with the majority. "I can't judge this" earns a one-off badge and is never penalised.

## Run the checks
```bash
cd community-lab
npm ci
npm run lint && npm run typecheck && npm test && npm run build
```

`npm test` includes 48 database tests: they run the migration in PGlite against a stub of Supabase's `auth` schema
(`supabase/test-stub.sql`) and act as signed-in users, so RLS policies are exercised. The first start of PGlite is slow
on a busy machine, so the test timeouts are generous (`vitest.config.ts`).

## What has and has not been checked
- **Checked:** lint, types, 125 unit and database tests (plus 22 Python tests for the export), a clean production build, and a smoke test of a built copy
  with a deliberately unreachable Supabase URL. The home, sign-in and sign-up pages rendered, and the Case desk and
  Submit pages redirected to `/login`, so they fail closed when the backend is unavailable.
- **Not checked:** anything against a real Supabase project (sign-up emails, real sessions, RLS as Supabase applies it,
  the server actions end to end), and any real browser or screen-reader test.

## Running it
1. Create a Supabase project and run `supabase/migrations/*.sql` in its SQL editor.
2. Copy `.env.example` to `.env.local` and fill in the project URL and the **public** key.
3. `npm run dev`.

Staff accounts are made by inserting a user's id into `public.staff` in the SQL editor (the user must sign up first). No page does this, and no API call can.

## Exporting a release
Run on the maintainer's own machine, never in CI or the app, because it needs the service-role key:

```powershell
$env:SUPABASE_URL = "https://<project>.supabase.co"
$env:SUPABASE_SERVICE_ROLE_KEY = "<service-role key>"   # environment only, never a command-line argument
$env:EXPORT_PSEUDONYM_SALT = "<a secret string; keep it the same for every release>"
python tools/lab/export_release.py --version 0.2.0
```

It exports only approved records that have two or more independent annotators and a clear right to redistribute
them. It builds the release in a `.partial` folder, runs `deduplicate`, `build_splits`, `validate_dataset` and
`report_dataset`, and only renames the folder if all of them pass. Skipped submissions are listed with a reason in
`export-report.json`. Annotators appear only as pseudonyms. See the docstring in the script for the full rules.

## Keys
Only the project URL and the public (anon or publishable) key ever go in the app (`.env.local`, which git ignores).
The service-role key bypasses every rule and must never be put in the app or pasted into chat.
