-- Minimal stand-in for the parts of Supabase the migration uses, so tests can run the real migration in PGlite
-- (in-process Postgres). Not deployed: Supabase provides the real auth schema, auth.uid() and these roles.
create schema auth;
create table auth.users (id uuid primary key, created_at timestamptz not null default now(), email text);
create function auth.uid() returns uuid language sql stable as $$
  select nullif(current_setting('request.jwt.claim.sub', true), '')::uuid
$$;
create role anon nologin;
create role authenticated nologin;
grant usage on schema public, auth to anon, authenticated;
grant execute on function auth.uid() to anon, authenticated;
-- Supabase lets anon and authenticated call any new function in public unless it is revoked
-- (https://supabase.com/docs/guides/database/functions). Reproduce that, so the tests catch a missing revoke.
alter default privileges in schema public grant execute on functions to anon, authenticated;
alter default privileges in schema public grant all on tables to anon, authenticated;
