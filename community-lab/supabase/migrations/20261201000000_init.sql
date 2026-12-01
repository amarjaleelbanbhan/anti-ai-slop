-- Community Lab schema v1 (docs/COMMUNITY-LAB-ARCHITECTURE.md §3-§7).
-- Browsers talk to Supabase directly, so every rule that matters is enforced here, in the database:
-- constraints and triggers for data rules, Row Level Security for who can read and write what,
-- and security-definer functions for staff actions. Application code is never the only check.

create type public.overall_label as enum ('not_slop', 'borderline', 'slop', 'insufficient_context', 'out_of_scope');
create type public.rights_basis as enum ('owns_content', 'cc_licensed', 'public_domain', 'quoted_with_permission');
create type public.submission_status as enum ('open', 'approved', 'rejected', 'withdrawn');
create type public.confidence_level as enum ('low', 'medium', 'high');
create type public.adjudication_decision as enum ('approve', 'reject', 'needs_more_votes');

-- Controlled vocabularies, copied from data/schema/taxonomy.json (a test keeps them in sync).
create table public.domains (domain text primary key);
create table public.taxonomy_tags (tag text primary key);

insert into public.domains (domain) values
  ('general_writing'),
  ('technical_documentation'),
  ('educational_content'),
  ('research_summary'),
  ('marketing_copy'),
  ('assistant_response'),
  ('workplace_deliverable');
insert into public.taxonomy_tags (tag) values
  ('generic_content'),
  ('low_information_density'),
  ('repetition'),
  ('templated_structure'),
  ('empty_framing'),
  ('tone_mismatch'),
  ('performative_enthusiasm'),
  ('unsupported_claim'),
  ('fabricated_reference'),
  ('citation_mismatch'),
  ('invented_detail'),
  ('false_personalization'),
  ('stale_or_undated_information'),
  ('missing_limitations'),
  ('source_misrepresentation'),
  ('no_concrete_example'),
  ('task_not_fulfilled'),
  ('off_topic'),
  ('incoherent'),
  ('factual_error'),
  ('sycophancy'),
  ('overconfidence'),
  ('unverified_completion_claim'),
  ('fabricated_result'),
  ('scope_drift'),
  ('excess_verbosity'),
  ('over_simplification'),
  ('missing_plan_elements'),
  ('high_stakes_unverified'),
  ('wrong_answer_key');

-- Staff (moderators and adjudicators) are added by the maintainer in the SQL editor. No app path writes here.
create table public.staff (user_id uuid primary key references auth.users (id) on delete cascade);

create function public.is_staff() returns boolean
language sql stable security definer set search_path = public as $$
  select exists (select 1 from public.staff where user_id = auth.uid());
$$;

create table public.submissions (
  id uuid primary key default gen_random_uuid(),
  created_by uuid not null default auth.uid() references auth.users (id),
  created_at timestamptz not null default now(),
  content text not null check (char_length(content) between 20 and 20000),
  domain text not null references public.domains (domain),
  subdomain text,
  purpose text not null check (char_length(purpose) >= 10),
  task_context text,
  -- Stored as text and shown as an inert link; the server never fetches it (no SSRF).
  source_url text check (source_url is null or source_url ~ '^https?://[^\s]+$'),
  source_license text,
  rights public.rights_basis not null,
  permission_basis text not null check (char_length(permission_basis) >= 10),
  consent_public_display boolean not null check (consent_public_display),
  consent_dataset_use boolean not null check (consent_dataset_use),
  submitter_reason text,
  status public.submission_status not null default 'open',
  withdrawn_at timestamptz
);

create table public.annotations (
  id uuid primary key default gen_random_uuid(),
  submission_id uuid not null references public.submissions (id) on delete cascade,
  annotator uuid not null default auth.uid() references auth.users (id),
  overall public.overall_label not null,
  severity smallint check (severity between 0 and 3),
  issue_tags text[] not null default '{}',
  rationale text not null,
  evidence_quotes text[] not null default '{}',
  suggested_fix text,
  confidence public.confidence_level not null,
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now(),
  unique (submission_id, annotator),
  -- Same rules as tools/dataset/validate_dataset.py and docs/ANNOTATION-WORKFLOW.md.
  constraint rationale_min_words check (array_length(regexp_split_to_array(btrim(rationale), '\s+'), 1) >= 8),
  constraint severity_matches_label check (
    (overall = 'not_slop' and severity = 0) or (overall = 'borderline' and severity = 1)
    or (overall = 'slop' and severity in (2, 3))
    or (overall in ('insufficient_context', 'out_of_scope') and severity is null)),
  constraint fix_required check (overall not in ('slop', 'borderline') or char_length(coalesce(suggested_fix, '')) > 0),
  constraint no_tags_on_not_slop check (overall <> 'not_slop' or cardinality(issue_tags) = 0)
);

create table public.annotation_revisions (
  id bigint generated always as identity primary key,
  annotation_id uuid not null references public.annotations (id) on delete cascade,
  previous jsonb not null,
  changed_at timestamptz not null default now()
);

create table public.adjudications (
  id uuid primary key default gen_random_uuid(),
  submission_id uuid not null references public.submissions (id) on delete cascade,
  adjudicator uuid not null references auth.users (id),
  decision public.adjudication_decision not null,
  final_label public.overall_label,
  notes text not null check (char_length(notes) >= 10),
  decided_at timestamptz not null default now(),
  constraint approve_needs_label check (decision <> 'approve' or final_label is not null)
);

create table public.moderation_reports (
  id uuid primary key default gen_random_uuid(),
  reporter uuid not null default auth.uid() references auth.users (id),
  submission_id uuid not null references public.submissions (id) on delete cascade,
  annotation_id uuid references public.annotations (id) on delete cascade,
  reason text not null check (char_length(reason) >= 10),
  created_at timestamptz not null default now(),
  resolved boolean not null default false
);

create table public.audit_log (
  id bigint generated always as identity primary key,
  actor uuid,
  action text not null,
  target uuid,
  detail jsonb,
  at timestamptz not null default now()
);

-- ---------------------------------------------------------------- triggers

create function public.check_submission_insert() returns trigger
language plpgsql security definer set search_path = public as $$
begin
  if (select count(*) from public.submissions
      where created_by = new.created_by and created_at > now() - interval '1 day') >= 10 then
    raise exception 'rate limit: at most 10 submissions per day';
  end if;
  return new;
end $$;

create trigger submissions_before_insert before insert on public.submissions
for each row execute function public.check_submission_insert();

create function public.check_annotation() returns trigger
language plpgsql security definer set search_path = public as $$
declare
  sub public.submissions;
  q text;
begin
  if tg_op = 'UPDATE' and (new.submission_id <> old.submission_id or new.annotator <> old.annotator) then
    raise exception 'submission and annotator cannot change';
  end if;
  select * into sub from public.submissions where id = new.submission_id;
  if sub.status <> 'open' then
    raise exception 'annotations can only be added or changed while the submission is open';
  end if;
  if sub.created_by = new.annotator then
    raise exception 'you cannot annotate your own submission';
  end if;
  if exists (select 1 from unnest(new.issue_tags) t where t not in (select tag from public.taxonomy_tags)) then
    raise exception 'unknown issue tag';
  end if;
  foreach q in array new.evidence_quotes loop
    if q = '' or position(q in sub.content) = 0 then
      raise exception 'evidence quote is not an exact substring of the content: %', q;
    end if;
  end loop;
  if tg_op = 'INSERT' and (select count(*) from public.annotations
      where annotator = new.annotator and created_at > now() - interval '1 hour') >= 60 then
    raise exception 'rate limit: at most 60 annotations per hour';
  end if;
  if tg_op = 'UPDATE' then
    insert into public.annotation_revisions (annotation_id, previous) values (old.id, to_jsonb(old));
    new.updated_at := now();
  end if;
  return new;
end $$;

create trigger annotations_before_write before insert or update on public.annotations
for each row execute function public.check_annotation();

-- ---------------------------------------------------------------- functions (the only write paths for status)

create function public.withdraw_submission(sid uuid) returns void
language plpgsql security definer set search_path = public as $$
begin
  if not exists (select 1 from public.submissions where id = sid and (created_by = auth.uid() or public.is_staff())) then
    raise exception 'only the submitter or staff can withdraw a submission';
  end if;
  update public.submissions set status = 'withdrawn', withdrawn_at = now() where id = sid;
  insert into public.audit_log (actor, action, target) values (auth.uid(), 'withdraw', sid);
end $$;

create function public.adjudicate(sid uuid, decision public.adjudication_decision, final_label public.overall_label, notes text)
returns void
language plpgsql security definer set search_path = public as $$
begin
  if not public.is_staff() then
    raise exception 'only staff can adjudicate';
  end if;
  if (select status from public.submissions where id = sid) = 'withdrawn' then
    raise exception 'withdrawn submissions cannot be adjudicated';
  end if;
  insert into public.adjudications (submission_id, adjudicator, decision, final_label, notes)
  values (sid, auth.uid(), decision, final_label, notes);
  update public.submissions
     set status = case decision when 'approve' then 'approved'::public.submission_status
                                when 'reject' then 'rejected'::public.submission_status
                                else 'open'::public.submission_status end
   where id = sid;
  insert into public.audit_log (actor, action, target, detail)
  values (auth.uid(), 'adjudicate', sid, jsonb_build_object('decision', decision, 'final_label', final_label));
end $$;

-- Anti-bandwagon (§4): vote counts are visible only to someone who has already voted on this submission, or to staff.
create function public.vote_summary(sid uuid) returns table (overall public.overall_label, votes bigint)
language plpgsql stable security definer set search_path = public as $$
begin
  if not (public.is_staff() or exists (select 1 from public.annotations where submission_id = sid and annotator = auth.uid())) then
    raise exception 'vote counts are hidden until you have voted on this submission';
  end if;
  return query select a.overall, count(*) from public.annotations a where a.submission_id = sid group by a.overall;
end $$;

-- Inputs for lib/consensus.ts, staff only. Includes account creation time, which clients cannot read.
create function public.consensus_inputs(sid uuid)
returns table (overall public.overall_label, rationale text, has_evidence boolean, by_submitter boolean, account_created_at timestamptz)
language plpgsql stable security definer set search_path = public as $$
begin
  if not public.is_staff() then
    raise exception 'only staff can read consensus inputs';
  end if;
  return query
    select a.overall, a.rationale, cardinality(a.evidence_quotes) > 0, a.annotator = s.created_by, u.created_at
      from public.annotations a
      join public.submissions s on s.id = a.submission_id
      join auth.users u on u.id = a.annotator
     where a.submission_id = sid;
end $$;

-- ---------------------------------------------------------------- privileges and Row Level Security

revoke all on all tables in schema public from anon, authenticated;
revoke execute on all functions in schema public from public, anon;

grant select on public.domains, public.taxonomy_tags to anon, authenticated;
grant select on public.submissions to anon, authenticated;
grant insert on public.submissions to authenticated;
grant select, insert, update on public.annotations to authenticated;
grant select on public.annotation_revisions, public.adjudications, public.audit_log, public.staff to authenticated;
grant select, insert on public.moderation_reports to authenticated;
grant execute on function public.is_staff(), public.withdraw_submission(uuid),
  public.adjudicate(uuid, public.adjudication_decision, public.overall_label, text),
  public.vote_summary(uuid), public.consensus_inputs(uuid) to authenticated;

alter table public.domains enable row level security;
alter table public.taxonomy_tags enable row level security;
alter table public.staff enable row level security;
alter table public.submissions enable row level security;
alter table public.annotations enable row level security;
alter table public.annotation_revisions enable row level security;
alter table public.adjudications enable row level security;
alter table public.moderation_reports enable row level security;
alter table public.audit_log enable row level security;

create policy vocab_read on public.domains for select to anon, authenticated using (true);
create policy tags_read on public.taxonomy_tags for select to anon, authenticated using (true);
create policy staff_read on public.staff for select to authenticated using (user_id = auth.uid() or public.is_staff());

-- Public visitors see only approved records; signed-in reviewers see everything not withdrawn, plus their own.
create policy submissions_public_read on public.submissions for select to anon using (status = 'approved');
create policy submissions_member_read on public.submissions for select to authenticated
  using (status <> 'withdrawn' or created_by = auth.uid() or public.is_staff());
create policy submissions_insert on public.submissions for insert to authenticated
  with check (created_by = auth.uid() and status = 'open' and withdrawn_at is null);

-- Each reviewer sees only their own annotations (no bandwagon); staff see all.
create policy annotations_read on public.annotations for select to authenticated
  using (annotator = auth.uid() or public.is_staff());
create policy annotations_insert on public.annotations for insert to authenticated with check (annotator = auth.uid());
create policy annotations_update on public.annotations for update to authenticated
  using (annotator = auth.uid()) with check (annotator = auth.uid());

create policy revisions_read on public.annotation_revisions for select to authenticated
  using (public.is_staff() or exists (select 1 from public.annotations a where a.id = annotation_id and a.annotator = auth.uid()));
create policy adjudications_read on public.adjudications for select to authenticated using (true);
create policy reports_insert on public.moderation_reports for insert to authenticated with check (reporter = auth.uid());
create policy reports_read on public.moderation_reports for select to authenticated using (reporter = auth.uid() or public.is_staff());
create policy audit_read on public.audit_log for select to authenticated using (public.is_staff());
