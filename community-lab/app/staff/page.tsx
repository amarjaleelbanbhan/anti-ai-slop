import Link from "next/link";
import { resolveReport } from "@/app/actions/staff";
import { NotConnected } from "@/components/NotConnected";
import { buildQueue, type InputRow } from "@/lib/staff";
import { requireStaff } from "@/lib/supabase";

export const metadata = { title: "Staff - Community Lab" };
export const dynamic = "force-dynamic";

const STATE_TEXT = {
  CONSENSUS_CANDIDATE: "Ready: reviewers agree. Check it before publishing.",
  DISPUTED: "Disputed: reviewers disagree.",
  INSUFFICIENT_VOTES: "Stale: too few votes after 30 days.",
  COLLECTING: "Collecting votes.",
} as const;

export default async function StaffPage() {
  const ctx = await requireStaff();
  if (!ctx) return (<><h1>Staff</h1><NotConnected /></>);
  if (!ctx.isStaff) return (<><h1>Staff</h1><p>This page is for staff only.</p></>);

  const [{ data: inputs }, { data: reports }] = await Promise.all([
    ctx.supabase.rpc("consensus_inputs_all"),
    ctx.supabase.from("moderation_reports").select("id, submission_id, reason, created_at").eq("resolved", false).order("created_at"),
  ]);
  const queue = buildQueue((inputs ?? []) as InputRow[]);

  return (
    <>
      <h1>Staff</h1>
      <p className="muted">
        Votes are evidence, not a ruling. You decide what enters the dataset, and every decision is logged.
      </p>

      <h2>Cases ({queue.length})</h2>
      {queue.length === 0 ? <p>No open cases.</p> : (
        <div className="scroll">
          <table>
            <thead><tr><th>Case</th><th>State</th><th>Votes</th><th>Top choice</th></tr></thead>
            <tbody>
              {queue.map((q) => (
                <tr key={q.id}>
                  <td><Link href={`/staff/${q.id}`}>Open case</Link><br /><span className="muted">{q.submittedAt.toISOString().slice(0, 10)}</span></td>
                  <td>{STATE_TEXT[q.consensus.state]}</td>
                  <td>{q.consensus.eligibleVotes}</td>
                  <td>{q.consensus.topLabel ? `${q.consensus.topLabel.replaceAll("_", " ")} (${Math.round(q.consensus.topShare * 100)}%)` : "-"}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}

      <h2>Open reports ({reports?.length ?? 0})</h2>
      {!reports?.length ? <p>No open reports.</p> : (
        <ul>
          {reports.map((r) => (
            <li key={r.id}>
              <Link href={`/staff/${r.submission_id}`}>Case</Link>: {r.reason}
              <form action={resolveReport} style={{ display: "inline", marginLeft: ".5rem" }}>
                <input type="hidden" name="report_id" value={r.id} />
                <button type="submit" className="secondary" style={{ marginTop: 0 }}>Mark resolved</button>
              </form>
            </li>
          ))}
        </ul>
      )}
    </>
  );
}
