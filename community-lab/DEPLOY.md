# Deploying the Community Lab

Nothing here has been run against a real Supabase or Vercel project. The steps follow the vendors' documentation,
read on 2026-12-02, and the tests in this repository. After you deploy, work through the checks at the end before
telling anyone to use the site.

You need two free accounts: **Supabase** (database and sign-in) and **Vercel** (hosting). Only you create them and
enter their keys. Never paste a key into chat, an issue or a commit.

## Limits to know first
- **Supabase Free:** 2 active projects per account, 500 MB database per project, 50,000 monthly active users, and a
  project is **paused after 1 week of inactivity** (checked on supabase.com/pricing). You restore a paused project
  from its dashboard. If OpenIELTS already uses one of your 2 projects, you have one left.
- **Vercel Hobby:** free, with monthly usage caps. I could not confirm from Vercel's Hobby and fair-use pages whether
  Hobby restricts commercial use. Read the fair-use section of Vercel's Terms of Service before launch.
- Supabase's built-in email sending for sign-up confirmations may be rate-limited on the free plan. That is not
  confirmed here; check **Authentication** in the dashboard, and add your own SMTP provider if sign-up emails fail.

## 1. Supabase
1. Create a project. Save its database password somewhere private (it is not needed by the app).
2. Open the **SQL editor** and run the five files in `community-lab/supabase/migrations/`, **in file-name order**, one
   at a time:
   1. `20261201000000_init.sql`
   2. `20261202000000_explorer.sql`
   3. `20261203000000_export_ready.sql`
   4. `20261204000000_staff_tools.sql`
   5. `20261205000000_revoke_default_function_grants.sql`

   Each must finish without an error before you run the next. Do not edit an applied migration; add a new file.
3. Open the URL configuration page (`supabase.com/dashboard/project/_/auth/url-configuration`). Supabase says the
   **Site URL** defaults to `http://localhost:3000` and is used by confirmation emails. Set it to your Vercel address
   once you have one (step 2 below), and add the same address under **Redirect URLs**.
4. From **Project Settings, API**, copy two values: the **project URL** and the **public key** (labelled `anon` or
   `publishable`). Do **not** copy the `service_role` key into the app.

## 2. Vercel
1. Create a new project and import this GitHub repository.
2. Before the first deploy, click **Edit** next to **Root Directory** and choose `community-lab`. The app is not at the
   repository root.
3. In the project's **Environment Variables**, add:
   - `NEXT_PUBLIC_SUPABASE_URL` = the project URL
   - `NEXT_PUBLIC_SUPABASE_PUBLISHABLE_KEY` = the public key

   `NEXT_PUBLIC_` values are compiled into the site when it is built, so **redeploy after changing them**. They are
   visible to anyone who opens the site, which is fine for the public key and the URL, and is the reason the
   `service_role` key must never be used here.
4. Deploy. Put the resulting address into Supabase's Site URL (Supabase step 3).

## 3. Make yourself staff
Staff accounts can approve and reject. No page and no API call can create one. Sign up on the site first, then run in
the Supabase SQL editor (replace the email):

```sql
insert into public.staff (user_id) select id from auth.users where email = 'you@example.com';
```

Add a second staff member before you rely on adjudication, so that one person does not review their own submission.

## 4. Check it before you trust it
Do these in order. Each one is a rule the tests cover in an emulated Postgres, so a failure here means the real
project differs from the emulation.

1. **Anonymous visitors cannot read submissions.** In PowerShell, using the public key:
   ```powershell
   Invoke-RestMethod -Uri "$env:URL/rest/v1/submissions?select=id" -Headers @{ apikey = $env:KEY }
   ```
   Expected: an error (permission denied). If it returns rows, stop and do not publish.
   Then check that a staff-only function is closed to anonymous visitors:
   ```powershell
   Invoke-RestMethod -Method Post -Uri "$env:URL/rest/v1/rpc/consensus_inputs_all" -Headers @{ apikey = $env:KEY; "Content-Type" = "application/json" } -Body "{}"
   ```
   Expected: `permission denied for function`. If it says "only staff can read consensus inputs", migration 5 was not run:
   the function refused the call, but the privilege layer is open. Run migration 5.
2. **The Explorer function works anonymously and exposes no account id:**
   ```powershell
   Invoke-RestMethod -Method Post -Uri "$env:URL/rest/v1/rpc/explorer" -Headers @{ apikey = $env:KEY; "Content-Type" = "application/json" } -Body "{}"
   ```
   Expected: `[]` for now, and later records without `created_by`.
3. **Sign up two test accounts and one more as staff.** Submit a text with account A. Sign in as B (after 24 hours,
   or temporarily set that account's `created_at` back in the SQL editor for the test only): it should appear in the
   Case desk, and B should not be able to see A's vote counts until B has voted.
4. **Account A cannot review its own text**, and the vote form rejects a quote that is not in the text.
5. **Staff approval:** approve a case with full final labels. It should appear in the Explorer. Withdraw it: it
   should disappear at once.
6. **Keyboard and screen reader:** tab through Submit, the Case desk and the staff form. Every control must be
   reachable and labelled. No one has done this yet.

## 5. Exporting a release
See `README.md`, "Exporting a release". It uses the `service_role` key, so run it only on your own machine.

## Keeping it alive
A free Supabase project pauses after a week without activity. If you expect quiet weeks, open the site regularly or
restore the project from the dashboard when it pauses. Nothing in this repository pings it.

## Adding a function later
Supabase lets any role, including anonymous visitors, call a new function in `public` unless it is revoked. In the same
migration that creates a function, run `revoke execute on function ... from public, anon, authenticated;` and then grant
only what is needed. `supabase/schema.test.ts` has a test that lists every function anonymous visitors can run and fails
if there is any besides `explorer` and `explorer_count`.
