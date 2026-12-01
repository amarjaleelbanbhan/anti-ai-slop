import Link from "next/link";
import { NotConnected } from "@/components/NotConnected";
import { LABELS } from "@/lib/consensus";
import { createClient } from "@/lib/supabase";
import { DOMAINS } from "@/lib/taxonomy";

export const metadata = { title: "Explorer - Community Lab" };
export const dynamic = "force-dynamic";

const PAGE = 20;
const pretty = (s: string) => s.replaceAll("_", " ");

type Row = {
  id: string; content: string; domain: string; purpose: string; task_context: string | null; source_license: string | null;
  final_label: string; adjudication_notes: string; decided_at: string;
  votes: Record<string, number>; voters: number; top_share: number;
};

export default async function Explorer({ searchParams }: { searchParams: Promise<Record<string, string | string[] | undefined>> }) {
  const sp = await searchParams;
  const one = (k: string) => (typeof sp[k] === "string" ? (sp[k] as string) : "");
  const domain = (DOMAINS as readonly string[]).includes(one("domain")) ? one("domain") : "";
  const label = (LABELS as readonly string[]).includes(one("label")) ? one("label") : "";
  const page = Math.max(1, Number.parseInt(one("page"), 10) || 1);

  const supabase = await createClient();
  if (!supabase) return (<><h1>Explorer</h1><NotConnected /></>);
  const filters = { p_domain: domain || null, p_label: label || null };
  const [{ data, error }, { data: total }] = await Promise.all([
    supabase.rpc("explorer", { ...filters, p_limit: PAGE, p_offset: (page - 1) * PAGE }),
    supabase.rpc("explorer_count", filters),
  ]);
  const rows = (data ?? []) as Row[];
  const pages = Math.max(1, Math.ceil(Number(total ?? 0) / PAGE));
  const link = (p: number) => {
    const q = new URLSearchParams();
    if (domain) q.set("domain", domain);
    if (label) q.set("label", label);
    q.set("page", String(p));
    return `/explore?${q}`;
  };

  return (
    <>
      <h1>Explorer</h1>
      <p className="muted">
        Records that reviewers voted on and staff approved. Each shows how reviewers voted and the staff decision. Votes
        are evidence, not a ruling, and disagreement is shown, not hidden.
      </p>
      <form method="get" className="panel">
        <label htmlFor="domain" style={{ marginTop: 0 }}>Kind of text</label>
        <select id="domain" name="domain" defaultValue={domain}>
          <option value="">All</option>
          {DOMAINS.map((d) => <option key={d} value={d}>{pretty(d)}</option>)}
        </select>
        <label htmlFor="label">Final decision</label>
        <select id="label" name="label" defaultValue={label}>
          <option value="">All</option>
          {LABELS.map((l) => <option key={l} value={l}>{pretty(l)}</option>)}
        </select>
        <button type="submit" className="secondary">Filter</button>
      </form>

      {error ? <p className="error" role="alert">Could not load records. Please try again later.</p> : null}
      {!error && rows.length === 0 ? <p>No approved records match yet.</p> : null}

      {rows.map((r) => (
        <article className="panel" key={r.id} aria-label={`Record: ${r.purpose}`}>
          <dl className="meta">
            <dt>Kind of text</dt><dd>{pretty(r.domain)}</dd>
            <dt>Purpose</dt><dd>{r.purpose}</dd>
            <dt>Final decision</dt><dd><strong>{pretty(r.final_label)}</strong>: {r.adjudication_notes}</dd>
            <dt>Reviewer votes</dt>
            <dd>
              {r.voters
                ? `${Object.entries(r.votes).map(([k, n]) => `${pretty(k)} ${n}`).join(", ")} (${r.voters} reviewers, top choice ${Math.round(Number(r.top_share) * 100)}%)`
                : "No reviewer votes recorded"}
            </dd>
            {r.source_license ? (<><dt>Licence</dt><dd>{r.source_license}</dd></>) : null}
          </dl>
          <details>
            <summary>Read the text</summary>
            {r.task_context ? <p className="muted">Context: {r.task_context}</p> : null}
            <blockquote className="case">{r.content}</blockquote>
          </details>
        </article>
      ))}

      {pages > 1 ? (
        <nav aria-label="Pages">
          {page > 1 ? <Link href={link(page - 1)}>Previous</Link> : null}
          <span>Page {page} of {pages}</span>
          {page < pages ? <Link href={link(page + 1)}>Next</Link> : null}
        </nav>
      ) : null}
    </>
  );
}
