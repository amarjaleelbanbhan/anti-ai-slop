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
