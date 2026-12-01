import { describe, expect, it } from "vitest";
import { computeConsensus, type Label, type Vote } from "./consensus";

const NOW = new Date("2026-12-01T12:00:00Z");
const SUBMITTED = new Date("2026-11-28T12:00:00Z");
const OLD_ACCOUNT = new Date("2026-01-01T00:00:00Z");
const RATIONALE = "The text names no feature or user, so readers learn nothing specific.";

function vote(label: Label, extra: Partial<Vote> = {}): Vote {
  return { label, rationale: RATIONALE, hasEvidence: false, bySubmitter: false, withdrawn: false, accountCreatedAt: OLD_ACCOUNT, ...extra };
}
const many = (n: number, label: Label, extra: Partial<Vote> = {}) => Array.from({ length: n }, () => vote(label, extra));

describe("worked cases from docs/COMMUNITY-LAB-ARCHITECTURE.md §4", () => {
  it("100 slop / 99 not_slop is DISPUTED (share 0.50)", () => {
    expect(computeConsensus([...many(100, "slop", { hasEvidence: true }), ...many(99, "not_slop")], SUBMITTED, NOW).state).toBe("DISPUTED");
  });
  it("4 slop is COLLECTING (below MIN_VOTES)", () => {
    expect(computeConsensus(many(4, "slop", { hasEvidence: true }), SUBMITTED, NOW).state).toBe("COLLECTING");
  });
  it("5 slop with 2 evidence votes is CONSENSUS_CANDIDATE", () => {
    const r = computeConsensus([...many(2, "slop", { hasEvidence: true }), ...many(3, "slop")], SUBMITTED, NOW);
    expect(r).toMatchObject({ state: "CONSENSUS_CANDIDATE", topLabel: "slop", topShare: 1, margin: 5 });
  });
  it("4 slop / 1 not_slop with 2 slop evidence votes is CONSENSUS_CANDIDATE", () => {
    const r = computeConsensus([...many(2, "slop", { hasEvidence: true }), ...many(2, "slop"), vote("not_slop")], SUBMITTED, NOW);
    expect(r).toMatchObject({ state: "CONSENSUS_CANDIDATE", topShare: 0.8, margin: 3 });
  });
  it("4 slop / 1 not_slop with only 1 evidence vote stays COLLECTING", () => {
    const r = computeConsensus([vote("slop", { hasEvidence: true }), ...many(3, "slop"), vote("not_slop")], SUBMITTED, NOW);
    expect(r.state).toBe("COLLECTING");
  });
  it("7 slop / 5 not_slop is DISPUTED (share 0.58)", () => {
    expect(computeConsensus([...many(7, "slop", { hasEvidence: true }), ...many(5, "not_slop")], SUBMITTED, NOW).state).toBe("DISPUTED");
  });
  it("9 insufficient_context / 1 slop is a candidate but not publishable", () => {
    const r = computeConsensus([...many(9, "insufficient_context"), vote("slop")], SUBMITTED, NOW);
    expect(r).toMatchObject({ state: "CONSENSUS_CANDIDATE", topLabel: "insufficient_context", publishable: false });
  });
});

describe("eligibility", () => {
  it("ignores the submitter, withdrawn votes, short rationales and accounts younger than 24 hours", () => {
    const young = new Date(NOW.getTime() - 23 * 3_600_000);
    const votes = [
      ...many(4, "slop", { hasEvidence: true }),
      vote("slop", { bySubmitter: true }),
      vote("slop", { withdrawn: true }),
      vote("slop", { rationale: "bad generic copy" }),
      vote("slop", { accountCreatedAt: young }),
    ];
    const r = computeConsensus(votes, SUBMITTED, NOW);
    expect(r.eligibleVotes).toBe(4);
    expect(r.state).toBe("COLLECTING");
  });
});

describe("other states", () => {
  it("becomes INSUFFICIENT_VOTES after 30 days below MIN_VOTES", () => {
    expect(computeConsensus(many(2, "slop"), new Date("2026-10-01T00:00:00Z"), NOW).state).toBe("INSUFFICIENT_VOTES");
  });
  it("goes to DISPUTED at MAX_VOTES_BEFORE_REVIEW without consensus", () => {
    // 10 slop (no evidence) / 5 not_slop: share 0.67, between the dispute and consensus shares
    expect(computeConsensus([...many(10, "slop"), ...many(5, "not_slop")], SUBMITTED, NOW).state).toBe("DISPUTED");
  });
  it("with no votes is COLLECTING with no top label", () => {
    expect(computeConsensus([], SUBMITTED, NOW)).toMatchObject({ state: "COLLECTING", topLabel: null, eligibleVotes: 0 });
  });
});
