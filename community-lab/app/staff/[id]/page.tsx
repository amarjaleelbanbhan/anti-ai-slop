import Link from "next/link";
import { resolveReport, withdrawCase } from "@/app/actions/staff";
import { NotConnected } from "@/components/NotConnected";
import { screenText } from "@/lib/screening";
import { requireStaff } from "@/lib/supabase";
import { AdjudicateForm } from "./AdjudicateForm";

export const metadata = { title: "Case - Staff - Community Lab" };
export const dynamic = "force-dynamic";

const pretty = (s: string) => s.replaceAll("_", " ");

export default async function StaffCase({ params }: { params: Promise<{ id: string }> }) {
  const { id } = await params;
  const ctx = await requireStaff();
  if (!ctx) return (<><h1>Case</h1><NotConnected /></>);
  if (!ctx.isStaff) return (<><h1>Case</h1><p>This page is for staff only.</p></>);

  const { data: sub } = await ctx.supabase.from("submissions").select("*").eq("id", id).maybeSingle();
  if (!sub) return (<><h1>Case</h1><p>No such case, or it was withdrawn. <Link href="/staff">Back to the queue</Link></p></>);
  const [{ data: votes }, { data: reports }] = await Promise.all([
    ctx.supabase.from("annotations").select("overall, severity, issue_tags, rationale, evidence_quotes, suggested_fix, confidence, annotator").eq("submission_id", id).order("created_at"),
    ctx.supabase.from("moderation_reports").select("id, reason, resolved").eq("submission_id", id).order("created_at"),
  ]);
  const flags = screenText(sub.content).filter((f) => f.severity === "warn");

  return (
    <>
      <p><Link href="/staff">&larr; Queue</Link></p>
      <h1>Case</h1>
      <dl className="meta">
        <dt>Status</dt><dd>{sub.status}</dd>
        <dt>Kind of text</dt><dd>{pretty(sub.domain)}</dd>
        <dt>Purpose</dt><dd>{sub.purpose}</dd>
        {sub.task_context ? (<><dt>Context</dt><dd>{sub.task_context}</dd></>) : null}
        <dt>Rights basis</dt><dd>{pretty(sub.rights)}: {sub.permission_basis}</dd>
        {sub.source_license ? (<><dt>Licence</dt><dd>{sub.source_license}</dd></>) : null}
        {sub.source_url ? (<><dt>Source</dt><dd>{sub.source_url}</dd></>) : null}
      </dl>
      {flags.length ? (
        <div className="notice" role="status">
          Possible personal data: {flags.map((f) => f.message).join("; ")}. Check the text before approving it.
        </div>
      ) : null}
      <blockquote className="case">{sub.content}</blockquote>

      {reports?.length ? (
        <section className="panel">
          <h2>Reports</h2>
          <ul>
            {reports.map((r) => (
              <li key={r.id}>
                {r.reason} {r.resolved ? "(resolved)" : (
                  <form action={resolveReport} style={{ display: "inline" }}>
                    <input type="hidden" name="report_id" value={r.id} />
                    <button type="submit" className="secondary" style={{ marginTop: 0 }}>Mark resolved</button>
                  </form>
                )}
              </li>
            ))}
          </ul>
        </section>
      ) : null}

      <h2>Votes ({votes?.length ?? 0})</h2>
      {!votes?.length ? <p>No votes yet.</p> : votes.map((a, i) => (
        <article className="panel" key={a.annotator}>
          <p><strong>Reviewer {i + 1}:</strong> {pretty(a.overall)}{a.severity !== null ? `, severity ${a.severity}` : ""} ({a.confidence} confidence)</p>
          {a.issue_tags.length ? <p>Tags: {a.issue_tags.map(pretty).join(", ")}</p> : null}
          <p>{a.rationale}</p>
          {a.evidence_quotes.length ? <p className="muted">Evidence: &ldquo;{a.evidence_quotes.join("; ")}&rdquo;</p> : null}
          {a.suggested_fix ? <p className="muted">Fix: {a.suggested_fix}</p> : null}
        </article>
      ))}

      {sub.status === "open" ? (
        <>
          <h2>Decide</h2>
          <AdjudicateForm submissionId={id} />
          <form action={withdrawCase}>
            <input type="hidden" name="submission_id" value={id} />
            <button type="submit" className="secondary">Withdraw this case (hides it immediately)</button>
          </form>
        </>
      ) : <p className="muted">This case is {sub.status}.</p>}
    </>
  );
}
