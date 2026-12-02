import Link from "next/link";
import { NotConnected } from "@/components/NotConnected";
import { computeProgress } from "@/lib/progress";
import { RANKS } from "@/lib/progress";
import { requireUser } from "@/lib/supabase";
import { ReportForm } from "./ReportForm";
import { VoteForm } from "./VoteForm";

export const metadata = { title: "Case desk - Community Lab" };
export const dynamic = "force-dynamic"; // per-user data; never prerender
const GUIDE = "https://github.com/amarjaleelbanbhan/anti-ai-slop/blob/main/data/ANNOTATION_GUIDE.md";

export default async function CaseDesk() {
  const ctx = await requireUser();
  if (!ctx) return (<><h1>Case desk</h1><NotConnected /></>);
  const { supabase, user } = ctx;

  // RLS lets a reviewer read only their own annotations, so this is exactly "my reviews".
  const { data: mine } = await supabase.from("annotations").select("submission_id, overall, evidence_quotes, created_at");
  const reviewed = mine ?? [];
  const progress = computeProgress(
    reviewed.map((a) => ({ createdAt: new Date(a.created_at), overall: a.overall, evidenceCount: a.evidence_quotes.length })),
  );

  let waiting = supabase.from("submissions").select("id", { count: "exact", head: true }).eq("status", "open").neq("created_by", user.id);
  let nextCase = supabase.from("submissions").select("id, content, domain, purpose, task_context, created_at").eq("status", "open").neq("created_by", user.id).order("created_at").limit(1);
  if (reviewed.length) {
    const ids = `(${reviewed.map((a) => a.submission_id).join(",")})`; // UUIDs from our own table, so safe to inline
    waiting = waiting.not("id", "in", ids);
    nextCase = nextCase.not("id", "in", ids);
  }
  const [{ count }, { data: rows }] = await Promise.all([waiting, nextCase]);
  const current = rows?.[0];

  const rankFrom = RANKS.find((r) => r.name === progress.rank)?.from ?? 0;
  const target = progress.nextRank ? progress.reviews + progress.nextRank.reviewsNeeded : rankFrom;

  return (
    <>
      <h1>Case desk</h1>
      <section className="panel" aria-labelledby="desk">
        <h2 id="desk">Your desk</h2>
        <div className="desk">
          <p className="stat"><b>{progress.rank}</b>rank</p>
          <p className="stat"><b>{progress.reviews}</b>cases closed</p>
          <p className="stat"><b>{progress.withEvidence}</b>with quoted evidence</p>
          <p className="stat"><b>{progress.streakDays}</b>day streak</p>
        </div>
        {progress.nextRank ? (
          <p>
            <label htmlFor="rank-progress" style={{ marginTop: 0 }}>
              {progress.nextRank.reviewsNeeded} more {progress.nextRank.reviewsNeeded === 1 ? "case" : "cases"} to {progress.nextRank.name}
            </label>
            <meter id="rank-progress" min={rankFrom} max={target} value={progress.reviews} />
          </p>
        ) : <p>Top rank reached.</p>}
        <details>
          <summary>Badges</summary>
          <ul className="badges">
            {progress.badges.map((b) => (
              <li key={b.id} className={b.earned ? "earned" : undefined}>
                <strong>{b.name}</strong> {b.earned ? "(earned)" : "(locked)"}<span className="hint">{b.how}</span>
              </li>
            ))}
          </ul>
        </details>
        <p className="muted">
          Rewards are for careful work: closing cases, quoting evidence, and admitting when you cannot judge. Nothing is
          awarded for agreeing with other reviewers or for choosing a particular verdict.
        </p>
      </section>

      {current ? (
        <section aria-labelledby="case">
          <h2 id="case">Case file{count ? ` (${count} waiting)` : ""}</h2>
          <dl className="meta">
            <dt>Kind of text</dt><dd>{current.domain.replaceAll("_", " ")}</dd>
            <dt>Purpose</dt><dd>{current.purpose}</dd>
            {current.task_context ? (<><dt>Context</dt><dd>{current.task_context}</dd></>) : null}
          </dl>
          <p className="muted">Judge it against that purpose. Read the <a href={GUIDE}>annotation guide</a> first if you have not. Do not guess who or what wrote it.</p>
          <blockquote className="case">{current.content}</blockquote>
          <VoteForm key={current.id} submissionId={current.id} content={current.content} />
          <ReportForm key={`report-${current.id}`} submissionId={current.id} />
        </section>
      ) : (
        <section className="panel">
          <h2>No cases waiting</h2>
          <p>You have reviewed everything available. New cases appear when people <Link href="/submit">submit texts</Link>.</p>
        </section>
      )}
    </>
  );
}
