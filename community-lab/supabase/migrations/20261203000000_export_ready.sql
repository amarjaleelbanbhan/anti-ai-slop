-- Make approved records exportable through the dataset validator (tools/dataset/validate_dataset.py).
-- Tracing the export path showed three gaps in migrations 1-2:
--   1. the validator needs dimension scores (slop needs one >= 2), but adjudication stored only a label and notes;
--   2. the validator requires issue tags on slop and borderline, but annotations did not;
--   3. records are exported as English, but the language was never recorded.

-- 3. English only, for now.
alter table public.submissions add column language text not null default 'en' check (language = 'en');

-- 2. Tags must match the verdict (severity_label_issues in validate_dataset.py).
alter table public.annotations drop constraint no_tags_on_not_slop;
alter table public.annotations add constraint tags_match_label check (
  (overall in ('slop', 'borderline') and cardinality(issue_tags) >= 1)
  or (overall in ('not_slop', 'insufficient_context', 'out_of_scope') and cardinality(issue_tags) = 0));

-- 1. The adjudicator records the final labels in full.
alter table public.adjudications
  add column final_severity smallint check (final_severity between 0 and 3),
  add column final_tags text[] not null default '{}',
  add column final_dimensions jsonb,
  add column final_rationale text,
  add column final_evidence text[] not null default '{}',
  add column final_fix text;

-- Same checks as severity_label_issues in tools/dataset/validate_dataset.py. Returns null when consistent.
create function public.final_label_problem(p_label public.overall_label, p_severity smallint, p_tags text[], p_dims jsonb)
returns text
language plpgsql stable set search_path = public as $$
declare
  dim_names constant text[] := array['factuality', 'relevance', 'information_density', 'coherence', 'specificity',
                                     'task_fulfilment', 'tone_fit', 'originality', 'evidence_quality'];
  max_dim int := -1;
  k text;
  v jsonb;
  tags text[] := coalesce(p_tags, '{}');
begin
  if p_dims is not null then
    if jsonb_typeof(p_dims) <> 'object' then
      return 'dimensions must be an object';
    end if;
    for k, v in select * from jsonb_each(p_dims) loop
      if k <> all (dim_names) then
        return 'unknown dimension ' || k;
      end if;
      if jsonb_typeof(v) = 'null' then
        continue;
      end if;
      if jsonb_typeof(v) <> 'number' or (v #>> '{}')::numeric not in (0, 1, 2, 3) then
        return 'dimension scores must be 0, 1, 2, 3 or null';
      end if;
      max_dim := greatest(max_dim, (v #>> '{}')::int);
    end loop;
  end if;
  if exists (select 1 from unnest(tags) t where t not in (select tag from public.taxonomy_tags)) then
    return 'unknown issue tag';
  end if;
  if p_label = 'not_slop' then
    if p_severity is distinct from 0 then return 'not_slop requires severity 0'; end if;
    if max_dim >= 2 then return 'not_slop cannot have a dimension score of 2 or more'; end if;
    if cardinality(tags) > 0 then return 'not_slop must not carry issue tags'; end if;
  elsif p_label = 'borderline' then
    if p_severity is distinct from 1 then return 'borderline requires severity 1'; end if;
    if cardinality(tags) = 0 then return 'borderline requires at least one issue tag'; end if;
  elsif p_label = 'slop' then
    if p_severity is null or p_severity not in (2, 3) then return 'slop requires severity 2 or 3'; end if;
    if max_dim < 2 then return 'slop requires at least one dimension score of 2 or more'; end if;
    if cardinality(tags) = 0 then return 'slop requires at least one issue tag'; end if;
  elsif p_label in ('insufficient_context', 'out_of_scope') then
    if p_severity is not null then return p_label || ' requires no severity'; end if;
    if cardinality(tags) > 0 then return p_label || ' must not carry issue tags'; end if;
  end if;
  return null;
end $$;

drop function public.adjudicate(uuid, public.adjudication_decision, public.overall_label, text);

create function public.adjudicate(
  p_sid uuid, p_decision public.adjudication_decision, p_label public.overall_label, p_notes text,
  p_severity smallint default null, p_tags text[] default '{}', p_dims jsonb default null,
  p_rationale text default null, p_evidence text[] default '{}', p_fix text default null)
returns void
language plpgsql security definer set search_path = public as $$
declare
  sub public.submissions;
  problem text;
  q text;
  tags text[] := coalesce(p_tags, '{}');
  quotes text[] := coalesce(p_evidence, '{}');
begin
  if not public.is_staff() then
    raise exception 'only staff can adjudicate';
  end if;
  select * into sub from public.submissions where id = p_sid;
  if not found then
    raise exception 'no such submission';
  end if;
  if sub.status = 'withdrawn' then
    raise exception 'withdrawn submissions cannot be adjudicated';
  end if;
  if p_decision = 'approve' then
    problem := public.final_label_problem(p_label, p_severity, tags, p_dims);
    if problem is not null then
      raise exception 'final labels invalid: %', problem;
    end if;
    if array_length(regexp_split_to_array(btrim(coalesce(p_rationale, '')), '\s+'), 1) < 8 then
      raise exception 'final labels invalid: the rationale needs at least 8 words';
    end if;
    if p_label in ('slop', 'borderline') and char_length(btrim(coalesce(p_fix, ''))) = 0 then
      raise exception 'final labels invalid: a suggested fix is required for slop and borderline';
    end if;
    foreach q in array quotes loop
      if q = '' or position(q in sub.content) = 0 then
        raise exception 'final labels invalid: evidence quote is not an exact substring of the content';
      end if;
    end loop;
  end if;
  insert into public.adjudications (submission_id, adjudicator, decision, final_label, notes,
                                    final_severity, final_tags, final_dimensions, final_rationale, final_evidence, final_fix)
  values (p_sid, auth.uid(), p_decision, p_label, p_notes, p_severity, tags, p_dims, p_rationale, quotes, p_fix);
  update public.submissions
     set status = case p_decision when 'approve' then 'approved'::public.submission_status
                                  when 'reject' then 'rejected'::public.submission_status
                                  else 'open'::public.submission_status end
   where id = p_sid;
  insert into public.audit_log (actor, action, target, detail)
  values (auth.uid(), 'adjudicate', p_sid, jsonb_build_object('decision', p_decision, 'final_label', p_label));
end $$;

revoke execute on function public.final_label_problem(public.overall_label, smallint, text[], jsonb) from public;
revoke execute on function public.adjudicate(uuid, public.adjudication_decision, public.overall_label, text, smallint, text[], jsonb, text, text[], text) from public;
grant execute on function public.adjudicate(uuid, public.adjudication_decision, public.overall_label, text, smallint, text[], jsonb, text, text[], text) to authenticated;
