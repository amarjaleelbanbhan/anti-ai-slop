// Consensus policy v1 (docs/COMMUNITY-LAB-ARCHITECTURE.md §4).
// The state is computed from the stored annotations every time it is needed, never stored, so it cannot drift.
// It only says whether a record is ready for staff review. A person always makes the final decision.

export const LABELS = ["not_slop", "borderline", "slop", "insufficient_context", "out_of_scope"] as const;
export type Label = (typeof LABELS)[number];

export const POLICY = {
  MIN_VOTES: 5,
  CONSENSUS_SHARE: 0.75,
  CONSENSUS_MARGIN: 3,
  DISPUTE_SHARE: 0.6,
  MAX_VOTES_BEFORE_REVIEW: 15,
  MIN_EVIDENCE_VOTES: 2,
  MIN_RATIONALE_WORDS: 8, // same rule as tools/dataset/validate_dataset.py
  MIN_ACCOUNT_AGE_HOURS: 24,
  COLLECTING_DAYS: 30,
} as const;

export type Vote = {
  label: Label;
  rationale: string;
  hasEvidence: boolean;
  bySubmitter: boolean;
  withdrawn: boolean;
  accountCreatedAt: Date;
};

export type ConsensusState = "COLLECTING" | "INSUFFICIENT_VOTES" | "CONSENSUS_CANDIDATE" | "DISPUTED";

export type Consensus = {
  state: ConsensusState;
  eligibleVotes: number;
  counts: Partial<Record<Label, number>>;
  topLabel: Label | null;
  topShare: number;
  margin: number;
  // insufficient_context and out_of_scope can be approved as feedback, never exported as training records.
  publishable: boolean;
};

const HOUR = 3_600_000;

export function isEligible(v: Vote, now: Date): boolean {
  const words = v.rationale.trim().split(/\s+/).filter(Boolean).length;
  const ageHours = (now.getTime() - v.accountCreatedAt.getTime()) / HOUR;
  return !v.withdrawn && !v.bySubmitter && words >= POLICY.MIN_RATIONALE_WORDS && ageHours >= POLICY.MIN_ACCOUNT_AGE_HOURS;
}

export function computeConsensus(votes: Vote[], submittedAt: Date, now: Date = new Date()): Consensus {
  const eligible = votes.filter((v) => isEligible(v, now));
  const counts: Partial<Record<Label, number>> = {};
  for (const v of eligible) counts[v.label] = (counts[v.label] ?? 0) + 1;
  const ranked = (Object.entries(counts) as [Label, number][]).sort((a, b) => b[1] - a[1]);
  const [top, second] = ranked;
  const n = eligible.length;
  const topLabel = top ? top[0] : null;
  const topShare = n ? top[1] / n : 0;
  const margin = top ? top[1] - (second ? second[1] : 0) : 0;
  const publishable = topLabel !== "insufficient_context" && topLabel !== "out_of_scope";
  const result = (state: ConsensusState): Consensus => ({ state, eligibleVotes: n, counts, topLabel, topShare, margin, publishable });

  if (n < POLICY.MIN_VOTES) {
    const ageDays = (now.getTime() - submittedAt.getTime()) / (24 * HOUR);
    return result(ageDays >= POLICY.COLLECTING_DAYS ? "INSUFFICIENT_VOTES" : "COLLECTING");
  }
  const needsEvidence = topLabel === "slop" || topLabel === "borderline";
  const evidenceVotes = eligible.filter((v) => v.label === topLabel && v.hasEvidence).length;
  const evidenceOk = !needsEvidence || evidenceVotes >= POLICY.MIN_EVIDENCE_VOTES;
  if (topShare >= POLICY.CONSENSUS_SHARE && margin >= POLICY.CONSENSUS_MARGIN && evidenceOk) {
    return result("CONSENSUS_CANDIDATE");
  }
  if (topShare < POLICY.DISPUTE_SHARE || n >= POLICY.MAX_VOTES_BEFORE_REVIEW) return result("DISPUTED");
  return result("COLLECTING");
}
