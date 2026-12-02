-- Staff queue and report handling (docs/COMMUNITY-LAB-ARCHITECTURE.md sections 5 and 10, stage 6).
-- Rule for every function added after migration 1: revoke execute from public in the same migration, then grant.

-- One call for the whole queue instead of one per submission. Includes open submissions that have no votes yet
-- (overall is null for those). Account creation time is returned only here, to staff, for the 24-hour voting rule.
create function public.consensus_inputs_all()
returns table (submission_id uuid, submitted_at timestamptz, overall public.overall_label, rationale text,
               has_evidence boolean, by_submitter boolean, account_created_at timestamptz)
language plpgsql stable security definer set search_path = public as $$
begin
  if not public.is_staff() then
    raise exception 'only staff can read consensus inputs';
  end if;
  return query
    select s.id, s.created_at, a.overall, a.rationale, cardinality(a.evidence_quotes) > 0,
           a.annotator = s.created_by, u.created_at
      from public.submissions s
      left join public.annotations a on a.submission_id = s.id
      left join auth.users u on u.id = a.annotator
     where s.status = 'open';
end $$;

create function public.resolve_report(p_id uuid) returns void
language plpgsql security definer set search_path = public as $$
begin
  if not public.is_staff() then
    raise exception 'only staff can resolve reports';
  end if;
  update public.moderation_reports set resolved = true where id = p_id;
  if not found then
    raise exception 'no such report';
  end if;
  insert into public.audit_log (actor, action, target) values (auth.uid(), 'resolve_report', p_id);
end $$;

revoke execute on function public.consensus_inputs_all(), public.resolve_report(uuid) from public;
grant execute on function public.consensus_inputs_all(), public.resolve_report(uuid) to authenticated;
