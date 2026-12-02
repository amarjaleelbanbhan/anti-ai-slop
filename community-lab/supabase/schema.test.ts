// Runs the real migration in PGlite (Postgres in-process) and checks the rules the database must enforce,
// acting as signed-in users so Row Level Security applies. This does not test Supabase itself.
import { readFileSync, readdirSync } from "node:fs";
import { join } from "node:path";
import { PGlite } from "@electric-sql/pglite";
import { beforeAll, beforeEach, describe, expect, it } from "vitest";

const DIR = join(__dirname, "migrations");
const STUB = readFileSync(join(__dirname, "test-stub.sql"), "utf8");
const MIGRATIONS = readdirSync(DIR).filter((f) => f.endsWith(".sql")).sort().map((f) => readFileSync(join(DIR, f), "utf8"));

const ALICE = "00000000-0000-0000-0000-00000000000a"; // submitter
const BOB = "00000000-0000-0000-0000-00000000000b"; // reviewer
const CARA = "00000000-0000-0000-0000-00000000000c"; // reviewer
const STAFF = "00000000-0000-0000-0000-0000000000ff";

const CONTENT = "Our robust platform empowers teams to unlock their full potential every day.";
const RATIONALE = "Names no feature or user, so a reader learns nothing about the product from this copy.";

let db: PGlite;
let template: File | Blob;

async function as<T>(user: string | null, fn: () => Promise<T>): Promise<T> {
  await db.exec(user ? `set role authenticated; select set_config('request.jwt.claim.sub', '${user}', false);`
    : `set role anon; select set_config('request.jwt.claim.sub', '', false);`);
  try {
    return await fn();
  } finally {
    await db.exec("reset role;");
  }
}

async function submit(user = ALICE, extra = ""): Promise<string> {
  const r = await as(user, () => db.query<{ id: string }>(
    `insert into public.submissions (content, domain, purpose, rights, permission_basis, consent_public_display, consent_dataset_use${extra ? ", " + extra.split("=")[0] : ""})
     values ($1, 'marketing_copy', 'Landing page hero for a note-taking app.', 'owns_content', 'I wrote this text myself.', true, true${extra ? ", " + extra.split("=")[1] : ""})
     returning id`, [CONTENT]));
  return r.rows[0].id;
}

async function annotate(user: string, sid: string, fields: Record<string, unknown> = {}) {
  const f = { overall: "slop", severity: 2, issue_tags: ["generic_content"], rationale: RATIONALE,
    evidence_quotes: ["unlock their full potential"], suggested_fix: "Say what the product does.", confidence: "high", ...fields };
  return as(user, () => db.query(
    `insert into public.annotations (submission_id, overall, severity, issue_tags, rationale, evidence_quotes, suggested_fix, confidence)
     values ($1, $2, $3, $4, $5, $6, $7, $8) returning id`,
    [sid, f.overall, f.severity, f.issue_tags, f.rationale, f.evidence_quotes, f.suggested_fix, f.confidence]));
}

// Staff adjudication helpers. Final labels must pass the same consistency rules as the dataset validator.
const FINAL = {
  slop: "2::smallint, array['generic_content'], '{\"specificity\": 3}'::jsonb, 'Names no feature or user, so a reader learns nothing from it.', array['unlock their full potential'], 'Say what the product does.'",
  not_slop: "0::smallint, array[]::text[], '{\"specificity\": 0}'::jsonb, 'Specific, accurate and fits its purpose, so nothing needs fixing.', array[]::text[], null",
};
function approve(sid: string, label: "slop" | "not_slop" = "slop", notes = "Clear consensus with evidence.") {
  return as(STAFF, () => db.query(`select public.adjudicate($1, 'approve', $2, $3, ${FINAL[label]})`, [sid, label, notes]));
}

beforeAll(async () => {
  // Build the migrated database once; each test starts from a copy of it.
  const base = new PGlite();
  await base.exec(STUB);
  for (const m of MIGRATIONS) await base.exec(m);
  template = await base.dumpDataDir();
  await base.close();
});

beforeEach(async () => {
  db = new PGlite({ loadDataDir: template });
  await db.exec(`insert into auth.users (id, created_at) values
    ('${ALICE}', now() - interval '10 days'), ('${BOB}', now() - interval '10 days'),
    ('${CARA}', now() - interval '1 hour'), ('${STAFF}', now() - interval '10 days');
    insert into public.staff (user_id) values ('${STAFF}');`);
});

describe("submissions", () => {
  it("a signed-in user can submit; anonymous visitors cannot", async () => {
    expect(await submit()).toMatch(/[0-9a-f-]{36}/);
    await expect(as(null, () => db.query(`insert into public.submissions (content, domain, purpose, rights, permission_basis, consent_public_display, consent_dataset_use)
      values ($1, 'marketing_copy', 'Some purpose text', 'owns_content', 'I wrote this myself.', true, true)`, [CONTENT]))).rejects.toThrow();
  });

  it("cannot submit as someone else, or pre-approved, or without both consents", async () => {
    await expect(submit(ALICE, `created_by='${BOB}'`)).rejects.toThrow(/row-level security/);
    await expect(submit(ALICE, "status='approved'")).rejects.toThrow(/row-level security/);
    await expect(submit(ALICE, "consent_dataset_use=false")).rejects.toThrow();
  });

  it("content cannot be edited by anyone through the API", async () => {
    const sid = await submit();
    await expect(as(ALICE, () => db.query("update public.submissions set content = 'changed text that is long enough' where id = $1", [sid])))
      .rejects.toThrow(/permission denied/);
  });

  it("anonymous visitors cannot read submissions directly", async () => {
    const sid = await submit();
    await approve(sid);
    await expect(as(null, () => db.query("select id from public.submissions"))).rejects.toThrow(/permission denied/);
  });

  it("only the submitter or staff can withdraw, and withdrawn content is hidden from reviewers", async () => {
    const sid = await submit();
    await expect(as(BOB, () => db.query("select public.withdraw_submission($1)", [sid]))).rejects.toThrow(/only the submitter/);
    await as(ALICE, () => db.query("select public.withdraw_submission($1)", [sid]));
    expect((await as(BOB, () => db.query("select id from public.submissions"))).rows).toHaveLength(0);
    expect((await as(ALICE, () => db.query("select status from public.submissions"))).rows).toEqual([{ status: "withdrawn" }]);
  });

  it("enforces the 10-per-day submission limit", async () => {
    for (let i = 0; i < 10; i++) await submit();
    await expect(submit()).rejects.toThrow(/at most 10 submissions/);
  });
});

describe("annotations", () => {
  it("accepts a valid annotation", async () => {
    const sid = await submit();
    expect((await annotate(BOB, sid)).rows).toHaveLength(1);
  });

  it("rejects the submitter annotating their own submission, and a second vote by the same person", async () => {
    const sid = await submit();
    await expect(annotate(ALICE, sid)).rejects.toThrow(/your own submission/);
    await annotate(BOB, sid);
    await expect(annotate(BOB, sid)).rejects.toThrow(/duplicate key/);
  });

  it.each([
    [{ evidence_quotes: ["not in the content"] }, /not an exact substring/],
    [{ issue_tags: ["made_up_tag"] }, /unknown issue tag/],
    [{ severity: 1 }, /severity_matches_label/],
    [{ rationale: "too short" }, /rationale_min_words/],
    [{ suggested_fix: null }, /fix_required/],
    [{ issue_tags: [] }, /tags_match_label/],
    [{ overall: "insufficient_context", severity: null, suggested_fix: null, evidence_quotes: [] }, /tags_match_label/],
    [{ overall: "not_slop", severity: 0, issue_tags: ["generic_content"], suggested_fix: null, evidence_quotes: [] }, /tags_match_label/],
  ])("rejects invalid annotation %j", async (fields, error) => {
    const sid = await submit();
    await expect(annotate(BOB, sid, fields)).rejects.toThrow(error);
  });

  it("cannot vote as another user", async () => {
    const sid = await submit();
    await expect(as(BOB, () => db.query(
      `insert into public.annotations (submission_id, annotator, overall, severity, rationale, suggested_fix, confidence)
       values ($1, $2, 'slop', 2, $3, 'fix', 'low')`, [sid, CARA, RATIONALE]))).rejects.toThrow(/row-level security/);
  });

  it("reviewers see only their own annotations; vote counts stay hidden until they vote", async () => {
    const sid = await submit();
    await annotate(BOB, sid);
    expect((await as(CARA, () => db.query("select id from public.annotations"))).rows).toHaveLength(0);
    await expect(as(CARA, () => db.query("select * from public.vote_summary($1)", [sid]))).rejects.toThrow(/hidden until you have voted/);
    await annotate(CARA, sid, { overall: "not_slop", severity: 0, issue_tags: [], evidence_quotes: [], suggested_fix: null });
    const counts = (await as(CARA, () => db.query("select overall, votes::int from public.vote_summary($1) order by overall", [sid]))).rows;
    expect(counts).toEqual([{ overall: "not_slop", votes: 1 }, { overall: "slop", votes: 1 }]);
  });

  it("keeps the previous version when a vote changes, and blocks changes after adjudication", async () => {
    const sid = await submit();
    const id = (await annotate(BOB, sid)).rows[0] as { id: string };
    await as(BOB, () => db.query("update public.annotations set severity = 3 where id = $1", [id.id]));
    const revs = (await as(BOB, () => db.query<{ previous: { severity: number } }>("select previous from public.annotation_revisions"))).rows;
    expect(revs.map((r) => r.previous.severity)).toEqual([2]);
    await as(STAFF, () => db.query("select public.adjudicate($1, 'reject', null, 'Not enough agreement to keep.')", [sid]));
    await expect(as(BOB, () => db.query("update public.annotations set severity = 2 where id = $1", [id.id]))).rejects.toThrow(/while the submission is open/);
  });
});

describe("explorer", () => {
  const explore = (user: string | null, args = "") => as(user, () => db.query<Record<string, unknown>>(`select * from public.explorer(${args})`));

  async function approved(label = "slop", voters: [string, Record<string, unknown>][] = []) {
    const sid = await submit();
    for (const [u, f] of voters) await annotate(u, sid, f);
    await approve(sid, label as "slop" | "not_slop");
    return sid;
  }

  it("shows only approved records, to anonymous visitors too", async () => {
    await submit(); // open, not approved
    expect((await explore(null)).rows).toHaveLength(0);
    const sid = await approved();
    const rows = (await explore(null)).rows;
    expect(rows).toHaveLength(1);
    expect(rows[0]).toMatchObject({ id: sid, final_label: "slop", adjudication_notes: "Clear consensus with evidence.", content: CONTENT });
    expect((await explore(BOB)).rows).toHaveLength(1);
  });

  it("never returns an account id or the submitter's private notes", async () => {
    await approved();
    const cols = Object.keys((await explore(null)).rows[0]);
    expect(cols).not.toContain("created_by");
    expect(cols).not.toContain("submitter_reason");
    expect(cols).not.toContain("permission_basis");
    expect(cols).not.toContain("source_url");
  });

  it("reports the vote distribution without identifying voters, and ignores the submitter's own vote", async () => {
    await approved("slop", [[BOB, {}], [CARA, { overall: "not_slop", severity: 0, issue_tags: [], evidence_quotes: [], suggested_fix: null }]]);
    const row = (await explore(null)).rows[0];
    expect(row).toMatchObject({ votes: { slop: 1, not_slop: 1 }, voters: 2 });
    expect(Number(row.top_share)).toBe(0.5);
  });

  it("filters by domain and label, and caps the page size", async () => {
    await approved("slop");
    await approved("not_slop");
    expect((await explore(null, "p_label => 'not_slop'")).rows).toHaveLength(1);
    expect((await explore(null, "p_domain => 'research_summary'")).rows).toHaveLength(0);
    expect((await explore(null, "p_limit => 1")).rows).toHaveLength(1);
    expect((await explore(null, "p_limit => 1000")).rows.length).toBeLessThanOrEqual(50);
    const count = await as(null, () => db.query<{ n: number }>("select public.explorer_count()::int as n"));
    expect(count.rows[0].n).toBe(2);
  });

  it("drops a record once it is withdrawn", async () => {
    const sid = await approved();
    await as(ALICE, () => db.query("select public.withdraw_submission($1)", [sid]));
    expect((await explore(null)).rows).toHaveLength(0);
  });

  it("cannot be bypassed through the other staff functions", async () => {
    await expect(as(null, () => db.query("select * from public.consensus_inputs($1)", [ALICE]))).rejects.toThrow(/permission denied/);
    await expect(as(null, () => db.query("select * from public.vote_summary($1)", [ALICE]))).rejects.toThrow(/permission denied/);
  });
});

describe("staff functions", () => {
  it("only staff can adjudicate or read consensus inputs, and every adjudication is audited", async () => {
    const sid = await submit();
    await annotate(BOB, sid);
    await expect(as(BOB, () => db.query(`select public.adjudicate($1, 'approve', 'slop', 'I approve my own vote.', ${FINAL.slop})`, [sid]))).rejects.toThrow(/only staff/);
    await expect(as(BOB, () => db.query("select * from public.consensus_inputs($1)", [sid]))).rejects.toThrow(/only staff/);
    const inputs = (await as(STAFF, () => db.query<{ by_submitter: boolean; has_evidence: boolean }>("select * from public.consensus_inputs($1)", [sid]))).rows;
    expect(inputs).toMatchObject([{ by_submitter: false, has_evidence: true }]);
    await approve(sid);
    expect((await as(STAFF, () => db.query("select action from public.audit_log"))).rows).toEqual([{ action: "adjudicate" }]);
    expect((await as(BOB, () => db.query("select action from public.audit_log"))).rows).toHaveLength(0);
  });

  it("approval requires a final label", async () => {
    const sid = await submit();
    await expect(as(STAFF, () => db.query(`select public.adjudicate($1, 'approve', null, 'Missing the final label.', ${FINAL.slop})`, [sid]))).rejects.toThrow(/final labels invalid|approve_needs_label/);
  });

  it("nobody can make themselves staff through the API", async () => {
    await expect(as(BOB, () => db.query("insert into public.staff (user_id) values ($1)", [BOB]))).rejects.toThrow(/permission denied/);
  });
});

describe("adjudication and export readiness", () => {
  const call = (user: string, args: string, params: unknown[]) => as(user, () => db.query(`select public.adjudicate(${args})`, params));
  const GOOD = "'Names no feature or user, so a reader learns nothing.'";

  it.each([
    ["slop with no dimension of 2 or more", `$1, 'approve', 'slop', 'ok notes here', 2::smallint, array['generic_content'], '{"specificity": 1}'::jsonb, ${GOOD}, array[]::text[], 'Fix it.'`, /at least one dimension score of 2/],
    ["slop with wrong severity", `$1, 'approve', 'slop', 'ok notes here', 1::smallint, array['generic_content'], '{"specificity": 3}'::jsonb, ${GOOD}, array[]::text[], 'Fix it.'`, /slop requires severity 2 or 3/],
    ["slop with no tags", `$1, 'approve', 'slop', 'ok notes here', 2::smallint, array[]::text[], '{"specificity": 3}'::jsonb, ${GOOD}, array[]::text[], 'Fix it.'`, /at least one issue tag/],
    ["unknown dimension", `$1, 'approve', 'slop', 'ok notes here', 2::smallint, array['generic_content'], '{"vibes": 3}'::jsonb, ${GOOD}, array[]::text[], 'Fix it.'`, /unknown dimension vibes/],
    ["short rationale", `$1, 'approve', 'slop', 'ok notes here', 2::smallint, array['generic_content'], '{"specificity": 3}'::jsonb, 'too short', array[]::text[], 'Fix it.'`, /at least 8 words/],
    ["slop with no fix", `$1, 'approve', 'slop', 'ok notes here', 2::smallint, array['generic_content'], '{"specificity": 3}'::jsonb, ${GOOD}, array[]::text[], null`, /suggested fix is required/],
    ["evidence not in content", `$1, 'approve', 'slop', 'ok notes here', 2::smallint, array['generic_content'], '{"specificity": 3}'::jsonb, ${GOOD}, array['not in the text'], 'Fix it.'`, /not an exact substring/],
    ["not_slop with a high dimension score", `$1, 'approve', 'not_slop', 'ok notes here', 0::smallint, array[]::text[], '{"specificity": 2}'::jsonb, 'Specific, accurate and fits its purpose, so nothing needs fixing.', array[]::text[], null`, /not_slop cannot have a dimension score of 2/],
  ])("rejects an approval with %s", async (_name, args, error) => {
    const sid = await submit();
    await expect(call(STAFF, args as string, [sid])).rejects.toThrow(error as RegExp);
    expect((await as(STAFF, () => db.query("select status from public.submissions where id = $1", [sid]))).rows).toEqual([{ status: "open" }]);
  });

  it("stores the final labels in full when valid", async () => {
    const sid = await submit();
    await approve(sid);
    const row = (await as(STAFF, () => db.query<Record<string, unknown>>("select * from public.adjudications"))).rows[0];
    expect(row).toMatchObject({ final_label: "slop", final_severity: 2, final_tags: ["generic_content"], final_dimensions: { specificity: 3 }, final_evidence: ["unlock their full potential"] });
  });

  it("a reject or a needs-more-votes decision needs no final labels", async () => {
    const sid = await submit();
    await call(STAFF, "$1, 'needs_more_votes', null, 'Only two reviewers so far.'", [sid]);
    await call(STAFF, "$1, 'reject', null, 'Not enough agreement to keep.'", [sid]);
    expect((await as(STAFF, () => db.query("select status from public.submissions where id = $1", [sid]))).rows).toEqual([{ status: "rejected" }]);
  });

  it("submissions are English only", async () => {
    await expect(as(ALICE, () => db.query(`insert into public.submissions (content, domain, purpose, rights, permission_basis, consent_public_display, consent_dataset_use, language)
      values ($1, 'marketing_copy', 'Some purpose text', 'owns_content', 'I wrote this myself.', true, true, 'fr')`, [CONTENT]))).rejects.toThrow(/language/);
  });
});

describe("withdrawal by the submitter", () => {
  it("lets a submitter see and withdraw their own text, from the open and approved states", async () => {
    const open = await submit();
    const done = await submit();
    await approve(done);
    for (const sid of [open, done]) await as(ALICE, () => db.query("select public.withdraw_submission($1)", [sid]));
    const mine = (await as(ALICE, () => db.query<{ status: string }>("select status from public.submissions where created_by = $1", [ALICE]))).rows;
    expect(mine.map((r) => r.status)).toEqual(["withdrawn", "withdrawn"]);
    expect((await as(null, () => db.query("select * from public.explorer()"))).rows).toHaveLength(0);
  });

  it("refuses a stranger, even for an approved record, and leaves it approved", async () => {
    const sid = await submit();
    await approve(sid);
    await expect(as(CARA, () => db.query("select public.withdraw_submission($1)", [sid]))).rejects.toThrow(/only the submitter/);
    expect((await as(null, () => db.query("select * from public.explorer()"))).rows).toHaveLength(1);
  });

  it("refuses an id that does not exist, the same way", async () => {
    await expect(as(ALICE, () => db.query("select public.withdraw_submission($1)", ["99999999-0000-4000-8000-000000000000"]))).rejects.toThrow(/only the submitter/);
  });

  it("hides a withdrawn text from reviewers and drops it from the staff queue", async () => {
    const sid = await submit();
    await as(ALICE, () => db.query("select public.withdraw_submission($1)", [sid]));
    expect((await as(BOB, () => db.query("select id from public.submissions"))).rows).toHaveLength(0);
    const queue = (await as(STAFF, () => db.query<{ submission_id: string }>("select submission_id from public.consensus_inputs_all()"))).rows;
    expect(queue.map((r) => r.submission_id)).not.toContain(sid);
  });

  it("refuses annotations on a withdrawn text", async () => {
    const sid = await submit();
    await as(ALICE, () => db.query("select public.withdraw_submission($1)", [sid]));
    await expect(annotate(BOB, sid)).rejects.toThrow();
  });
});

describe("staff queue and reports", () => {
  it("consensus_inputs_all is staff-only and covers open submissions, including ones with no votes", async () => {
    const withVotes = await submit();
    const empty = await submit();
    const closed = await submit();
    await annotate(BOB, withVotes);
    await as(STAFF, () => db.query("select public.adjudicate($1, 'reject', null, 'Not enough agreement to keep.')", [closed]));
    await expect(as(BOB, () => db.query("select * from public.consensus_inputs_all()"))).rejects.toThrow(/only staff/);
    await expect(as(null, () => db.query("select * from public.consensus_inputs_all()"))).rejects.toThrow(/permission denied/);
    const rows = (await as(STAFF, () => db.query<{ submission_id: string; overall: string | null; by_submitter: boolean | null }>("select * from public.consensus_inputs_all()"))).rows;
    expect(rows.map((r) => r.submission_id).sort()).toEqual([empty, withVotes].sort());
    expect(rows.find((r) => r.submission_id === empty)?.overall).toBeNull();
    expect(rows.find((r) => r.submission_id === withVotes)).toMatchObject({ overall: "slop", by_submitter: false });
  });

  it("any signed-in user can report a case; only staff can read and resolve reports, and it is audited", async () => {
    const sid = await submit();
    await as(BOB, () => db.query("insert into public.moderation_reports (submission_id, reason) values ($1, 'Contains a private phone number.')", [sid]));
    expect((await as(CARA, () => db.query("select id from public.moderation_reports"))).rows).toHaveLength(0);
    const id = (await as(STAFF, () => db.query<{ id: string }>("select id from public.moderation_reports"))).rows[0].id;
    await expect(as(BOB, () => db.query("select public.resolve_report($1)", [id]))).rejects.toThrow(/only staff/);
    await as(STAFF, () => db.query("select public.resolve_report($1)", [id]));
    expect((await as(STAFF, () => db.query("select resolved from public.moderation_reports"))).rows).toEqual([{ resolved: true }]);
    expect((await as(STAFF, () => db.query("select action from public.audit_log"))).rows).toEqual([{ action: "resolve_report" }]);
    await expect(as(STAFF, () => db.query("select public.resolve_report($1)", [sid]))).rejects.toThrow(/no such report/);
  });

  it("a report needs a real reason and cannot be filed as someone else", async () => {
    const sid = await submit();
    await expect(as(BOB, () => db.query("insert into public.moderation_reports (submission_id, reason) values ($1, 'bad')", [sid]))).rejects.toThrow();
    await expect(as(BOB, () => db.query("insert into public.moderation_reports (reporter, submission_id, reason) values ($1, $2, 'Looks like copied text.')", [CARA, sid]))).rejects.toThrow(/row-level security/);
  });
});

describe("function privileges (Supabase lets any role call a new function unless it is revoked)", () => {
  // Every function except the intentionally public ones must be unreachable for anonymous visitors.
  const staffOnly = [
    "public.consensus_inputs_all()",
    "public.resolve_report('00000000-0000-0000-0000-000000000001')",
    "public.adjudicate('00000000-0000-0000-0000-000000000001', 'reject', null, 'a note long enough')",
    "public.final_label_problem('slop', 2::smallint, array['generic_content'], null)",
    "public.consensus_inputs('00000000-0000-0000-0000-000000000001')",
    "public.vote_summary('00000000-0000-0000-0000-000000000001')",
    "public.withdraw_submission('00000000-0000-0000-0000-000000000001')",
  ];

  it.each(staffOnly)("anonymous visitors cannot execute %s", async (call) => {
    await expect(as(null, () => db.query(`select * from ${call}`))).rejects.toThrow(/permission denied/);
  });

  it("signed-in users cannot execute the validation helper or the trigger functions directly", async () => {
    await expect(as(BOB, () => db.query("select public.final_label_problem('slop', 2::smallint, array['generic_content'], null)"))).rejects.toThrow(/permission denied/);
    await expect(as(BOB, () => db.query("select public.check_annotation()"))).rejects.toThrow(/permission denied/);
  });

  it("the only functions anonymous visitors can run are the public ones", async () => {
    const rows = (await db.query<{ name: string }>(
      `select p.proname as name from pg_proc p join pg_namespace n on n.oid = p.pronamespace
        where n.nspname = 'public' and has_function_privilege('anon', p.oid, 'execute') order by 1`)).rows;
    expect(rows.map((r) => r.name)).toEqual(["explorer", "explorer_count"]);
  });
});

describe("taxonomy sync", () => {
  it("the migration's domains and tags match data/schema/taxonomy.json", async () => {
    const tax = JSON.parse(readFileSync(join(__dirname, "..", "..", "data", "schema", "taxonomy.json"), "utf8"));
    const domains = (await db.query<{ domain: string }>("select domain from public.domains")).rows.map((r) => r.domain);
    const tags = (await db.query<{ tag: string }>("select tag from public.taxonomy_tags")).rows.map((r) => r.tag);
    expect(domains.sort()).toEqual(Object.keys(tax.domains).sort());
    expect(tags.sort()).toEqual(Object.keys(tax.tags).sort());
  });
});
