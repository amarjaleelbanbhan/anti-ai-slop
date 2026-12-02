import Link from "next/link";
import { NotConnected } from "@/components/NotConnected";
import { STATUS_TEXT, canWithdraw, snippet, type Status } from "@/lib/submissions";
import { requireUser } from "@/lib/supabase";
import { WithdrawForm } from "./WithdrawForm";

export const metadata = { title: "My submissions - Community Lab" };
export const dynamic = "force-dynamic";

export default async function MySubmissions() {
  const ctx = await requireUser();
  if (!ctx) return (<><h1>My submissions</h1><NotConnected /></>);

  // RLS lets a submitter read their own rows, including withdrawn ones; nobody else's.
  const { data, error } = await ctx.supabase
    .from("submissions")
    .select("id, created_at, domain, purpose, status, content")
    .eq("created_by", ctx.user.id)
    .order("created_at", { ascending: false });
  const rows = data ?? [];

  return (
    <>
      <h1>My submissions</h1>
      <p className="muted">
        Texts you submitted. You can withdraw one at any time. You never see how reviewers voted on your own text.
      </p>
      {error ? <p className="error" role="alert">Could not load your submissions. Please try again later.</p> : null}
      {!error && rows.length === 0 ? <p>You have not submitted anything yet. <Link href="/submit">Submit a text</Link>.</p> : null}
      {rows.map((r) => (
        <article className="panel" key={r.id} aria-label={`Submission: ${r.purpose}`}>
          <dl className="meta">
            <dt>Submitted</dt><dd>{String(r.created_at).slice(0, 10)}</dd>
            <dt>Kind of text</dt><dd>{r.domain.replaceAll("_", " ")}</dd>
            <dt>Purpose</dt><dd>{r.purpose}</dd>
            <dt>Status</dt><dd><strong>{STATUS_TEXT[r.status as Status] ?? r.status}</strong></dd>
          </dl>
          <p className="muted">{snippet(r.content)}</p>
          {canWithdraw(r.status) ? <WithdrawForm submissionId={r.id} approved={r.status === "approved"} /> : null}
        </article>
      ))}
    </>
  );
}
