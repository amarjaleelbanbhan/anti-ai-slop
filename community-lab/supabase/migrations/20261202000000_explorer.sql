-- Public Explorer (docs/COMMUNITY-LAB-ARCHITECTURE.md §8).
-- Migration 1 let anonymous visitors read approved submissions directly. That also exposed created_by (a user id)
-- and the submitter's private notes through the REST API. Public access now goes only through explorer(), which
-- returns a fixed set of columns and never any account identifier.
-- Rule for every function added after migration 1: revoke execute from public in the same migration, then grant.

drop policy submissions_public_read on public.submissions;
revoke select on public.submissions from anon;

create function public.explorer(
  p_domain text default null,
  p_label public.overall_label default null,
  p_limit int default 20,
  p_offset int default 0)
returns table (
  id uuid, content text, domain text, purpose text, task_context text, source_license text, rights public.rights_basis,
  final_label public.overall_label, adjudication_notes text, decided_at timestamptz,
  votes jsonb, voters int, top_share numeric)
language sql stable security definer set search_path = public as $$
  select s.id, s.content, s.domain, s.purpose, s.task_context, s.source_license, s.rights,
         j.final_label, j.notes, j.decided_at,
         coalesce(v.votes, '{}'::jsonb), coalesce(v.voters, 0), coalesce(v.top_share, 0)
    from public.submissions s
    -- the decision that approved it (the most recent approval)
    join lateral (
      select a.final_label, a.notes, a.decided_at from public.adjudications a
       where a.submission_id = s.id and a.decision = 'approve'
       order by a.decided_at desc limit 1) j on true
    left join lateral (
      select jsonb_object_agg(c.overall, c.n) as votes, sum(c.n)::int as voters,
             round(max(c.n)::numeric / nullif(sum(c.n), 0), 2) as top_share
        from (select an.overall, count(*) as n from public.annotations an
               where an.submission_id = s.id and an.annotator <> s.created_by group by an.overall) c) v on true
   where s.status = 'approved'
     and (p_domain is null or s.domain = p_domain)
     and (p_label is null or j.final_label = p_label)
   order by j.decided_at desc, s.id
   limit least(greatest(p_limit, 1), 50) offset greatest(p_offset, 0)
$$;

create function public.explorer_count(p_domain text default null, p_label public.overall_label default null)
returns bigint
language sql stable security definer set search_path = public as $$
  select count(*) from public.submissions s
   join lateral (select a.final_label from public.adjudications a
                  where a.submission_id = s.id and a.decision = 'approve'
                  order by a.decided_at desc limit 1) j on true
   where s.status = 'approved'
     and (p_domain is null or s.domain = p_domain)
     and (p_label is null or j.final_label = p_label)
$$;

revoke execute on function public.explorer(text, public.overall_label, int, int), public.explorer_count(text, public.overall_label) from public;
grant execute on function public.explorer(text, public.overall_label, int, int), public.explorer_count(text, public.overall_label) to anon, authenticated;
