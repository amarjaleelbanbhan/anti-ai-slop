# Community Lab (Phase 2, in progress)

A small web app for people to submit real texts with their permission, and for reviewers to label them
independently. Approved records go into the dataset through the existing Python validator. The design is in
[`docs/COMMUNITY-LAB-ARCHITECTURE.md`](../docs/COMMUNITY-LAB-ARCHITECTURE.md).

**Status: stages 1–2 of 7.**

| Part | State |
|---|---|
| Database schema, constraints, Row Level Security, staff functions (`supabase/migrations/`) | Written and tested in PGlite, an in-process Postgres. **Not yet applied to a real Supabase project** |
| Consensus policy (`lib/consensus.ts`) | Written and tested on the design's worked cases |
| Sign-in, Submit, Label, Explorer, staff pages | Not built. `app/page.tsx` is still the Next.js starter page |
| Python export to `data/releases/` | Not built |
| Deployment | Not done. The maintainer creates the Supabase and Vercel projects |

## Stack
- Next.js on Vercel (Hobby, free).
- Supabase Free for Postgres and email/password sign-in.

Every rule is enforced in the database, because browsers talk to Supabase directly. The app's server code is never
the only check.

## Run the checks
```bash
cd community-lab
npm ci
npm run lint && npm run typecheck && npm test && npm run build
```

`npm test` runs the migration in PGlite against a stub of Supabase's `auth` schema (`supabase/test-stub.sql`) and
acts as signed-in users, so RLS policies are exercised. This shows that the SQL behaves as intended in Postgres. It
does not show that a real Supabase project is configured correctly; that needs a check after deployment.

## Keys
Only the project URL and the public anon key ever go in the app (`.env.local`, which git ignores). The service-role
key bypasses every rule and must never be put in the app or pasted into chat.
