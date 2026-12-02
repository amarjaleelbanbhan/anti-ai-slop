-- Close a gap found on the live project on 2026-12-03.
-- Supabase lets any role, including anon, call a new function in public unless it is revoked
-- (https://supabase.com/docs/guides/database/functions). Migrations 1 to 4 revoked execute from PUBLIC, and migration 1
-- also from anon for the functions that existed then. Functions added later (adjudicate, final_label_problem,
-- consensus_inputs_all, resolve_report, explorer) kept the default grant to anon and authenticated.
-- Nothing leaked: each staff function checks is_staff() inside and refuses everyone else. But the privilege layer was
-- open, and that is the layer meant to stop a call before any code runs.
--
-- This is a new migration because migrations 1 to 4 were already applied. Never edit an applied migration.

revoke execute on all functions in schema public from public, anon, authenticated;

-- Signed-in users: the functions the app calls. Staff-only ones refuse non-staff themselves.
grant execute on function
  public.is_staff(),
  public.withdraw_submission(uuid),
  public.adjudicate(uuid, public.adjudication_decision, public.overall_label, text, smallint, text[], jsonb, text, text[], text),
  public.vote_summary(uuid),
  public.consensus_inputs(uuid),
  public.consensus_inputs_all(),
  public.resolve_report(uuid)
to authenticated;

-- Everyone, including anonymous visitors: the public Explorer, and nothing else.
grant execute on function
  public.explorer(text, public.overall_label, int, int),
  public.explorer_count(text, public.overall_label)
to anon, authenticated;

-- Functions created from now on do not get the default grant to anon and authenticated.
-- A new function must still be revoked from PUBLIC and granted on purpose, in the same migration.
alter default privileges in schema public revoke execute on functions from anon, authenticated;
