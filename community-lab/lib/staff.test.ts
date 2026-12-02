import { describe, expect, it } from "vitest";
import { parseAdjudication } from "./adjudication";
import { POLICY } from "./consensus";
import { buildQueue, type InputRow } from "./staff";

const NOW = new Date("2026-12-10T12:00:00Z");
const RATIONALE = "Names no feature or user, so a reader learns nothing specific about the product.";
const CONTENT = "Our robust platform empowers teams to unlock their full potential every day.";

function vote(sid: string, overall: InputRow["overall"], extra: Partial<InputRow> = {}): InputRow {
  return { submission_id: sid, submitted_at: "2026-12-05T00:00:00Z", overall, rationale: RATIONALE, has_evidence: true, by_submitter: false, account_created_at: "2026-01-01T00:00:00Z", ...extra };
}
const many = (sid: string, label: InputRow["overall"], n: number, extra: Partial<InputRow> = {}) => Array.from({ length: n }, () => vote(sid, label, extra));

describe("buildQueue", () => {
  it("puts consensus candidates first, then disputes, then stale and still-collecting items", () => {
    const rows = [
      ...many("collecting", "slop", 2),
      ...many("disputed", "slop", 4), ...many("disputed", "not_slop", 4),
      ...many("candidate", "slop", 5),
      ...many("stale", "slop", 1).map((r) => ({ ...r, submitted_at: "2026-10-01T00:00:00Z" })),
    ];
    expect(buildQueue(rows, NOW).map((q) => [q.id, q.consensus.state])).toEqual([
      ["candidate", "CONSENSUS_CANDIDATE"], ["disputed", "DISPUTED"], ["stale", "INSUFFICIENT_VOTES"], ["collecting", "COLLECTING"],
    ]);
  });

  it("keeps a submission with no votes in the queue as collecting", () => {
    const q = buildQueue([vote("new", null, { rationale: null, has_evidence: null, by_submitter: null, account_created_at: null })], NOW);
    expect(q).toHaveLength(1);
    expect(q[0].consensus).toMatchObject({ state: "COLLECTING", eligibleVotes: 0 });
  });

  it("applies the eligibility rules: the submitter's vote, thin rationales and brand-new accounts do not count", () => {
    const rows = [
      ...many("s", "slop", 4),
      vote("s", "slop", { by_submitter: true }),
      vote("s", "slop", { rationale: "too short" }),
      vote("s", "slop", { account_created_at: new Date(NOW.getTime() - 3_600_000).toISOString() }),
    ];
    expect(buildQueue(rows, NOW)[0].consensus.eligibleVotes).toBe(4);
  });

  it("orders items in the same state by how long they have waited", () => {
    const rows = [
      ...many("newer", "slop", 5).map((r) => ({ ...r, submitted_at: "2026-12-08T00:00:00Z" })),
      ...many("older", "slop", 5).map((r) => ({ ...r, submitted_at: "2026-12-02T00:00:00Z" })),
    ];
    expect(buildQueue(rows, NOW).map((q) => q.id)).toEqual(["older", "newer"]);
  });
});

function form(fields: Record<string, string | string[]>): FormData {
  const f = new FormData();
  for (const [k, v] of Object.entries(fields)) for (const x of Array.isArray(v) ? v : [v]) f.append(k, x);
  return f;
}
const APPROVE = {
  submission_id: "s1", decision: "approve", notes: "Clear consensus with evidence.", final_label: "slop", final_severity: "2",
  final_tags: ["generic_content"], final_rationale: RATIONALE, final_evidence: "unlock their full potential",
  final_fix: "Say what the product does.", dim_specificity: "3",
};

describe("parseAdjudication", () => {
  it("builds the database call for a valid approval", () => {
    const r = parseAdjudication(form(APPROVE), CONTENT);
    expect(r.ok && r.args).toEqual({
      p_sid: "s1", p_decision: "approve", p_label: "slop", p_notes: "Clear consensus with evidence.", p_severity: 2,
      p_tags: ["generic_content"], p_dims: { specificity: 3 }, p_rationale: RATIONALE, p_evidence: ["unlock their full potential"],
      p_fix: "Say what the product does.",
    });
  });

  it.each([
    [{ final_label: "" }, "final_label"],
    [{ final_tags: [] }, "final_tags"],
    [{ final_tags: ["made_up"] }, "final_tags"],
    [{ dim_specificity: "1" }, "dims"],
    [{ dim_specificity: "9" }, "dim_specificity"],
    [{ final_rationale: "too short" }, "final_rationale"],
    [{ final_fix: "" }, "final_fix"],
    [{ final_evidence: "not in the text" }, "final_evidence"],
    [{ final_severity: "1" }, "final_severity"],
    [{ notes: "ok" }, "notes"],
    [{ decision: "maybe" }, "decision"],
  ])("rejects %j", (change, field) => {
    const r = parseAdjudication(form({ ...APPROVE, ...change }), CONTENT);
    expect(r.ok).toBe(false);
    if (!r.ok) expect(Object.keys(r.errors)).toContain(field);
  });

  it("sets the fixed severity for not_slop and rejects a high dimension score there", () => {
    const base = { ...APPROVE, final_label: "not_slop", final_severity: "", final_tags: [], final_fix: "", final_evidence: "", dim_specificity: "0" };
    const ok = parseAdjudication(form(base), CONTENT);
    expect(ok.ok && ok.args).toMatchObject({ p_label: "not_slop", p_severity: 0, p_tags: [], p_fix: null });
    const bad = parseAdjudication(form({ ...base, dim_specificity: "2" }), CONTENT);
    expect(!bad.ok && Object.keys(bad.errors)).toContain("dims");
  });

  it("needs only a decision and a note to reject or ask for more votes", () => {
    for (const decision of ["reject", "needs_more_votes"]) {
      const r = parseAdjudication(form({ submission_id: "s1", decision, notes: "Not enough agreement to keep." }), CONTENT);
      expect(r.ok && r.args).toMatchObject({ p_decision: decision, p_label: null, p_severity: null, p_dims: null, p_tags: [] });
    }
  });

  it("uses the same minimum rationale length as the votes", () => {
    expect(POLICY.MIN_RATIONALE_WORDS).toBe(8);
  });
});
