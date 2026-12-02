// Staff queue: which open submissions are ready for a person to decide. The state is computed from the stored votes
// (lib/consensus.ts); it only orders the queue. Only an adjudicator can approve or reject anything.

import { computeConsensus, type Consensus, type ConsensusState, type Label, type Vote } from "./consensus";

// One row per vote from the database function consensus_inputs_all(); overall is null for a submission with no votes.
export type InputRow = {
  submission_id: string;
  submitted_at: string;
  overall: Label | null;
  rationale: string | null;
  has_evidence: boolean | null;
  by_submitter: boolean | null;
  account_created_at: string | null;
};

export type QueueItem = { id: string; submittedAt: Date; consensus: Consensus };

// Needs a decision first: a candidate (check it before publishing), then a dispute, then stale items.
const PRIORITY: Record<ConsensusState, number> = { CONSENSUS_CANDIDATE: 0, DISPUTED: 1, INSUFFICIENT_VOTES: 2, COLLECTING: 3 };

export function buildQueue(rows: InputRow[], now: Date = new Date()): QueueItem[] {
  const bySubmission = new Map<string, { submittedAt: Date; votes: Vote[] }>();
  for (const r of rows) {
    const entry = bySubmission.get(r.submission_id) ?? { submittedAt: new Date(r.submitted_at), votes: [] };
    if (r.overall !== null && r.account_created_at !== null) {
      entry.votes.push({
        label: r.overall,
        rationale: r.rationale ?? "",
        hasEvidence: Boolean(r.has_evidence),
        bySubmitter: Boolean(r.by_submitter),
        withdrawn: false, // annotations are never soft-deleted; a withdrawn submission leaves the queue instead
        accountCreatedAt: new Date(r.account_created_at),
      });
    }
    bySubmission.set(r.submission_id, entry);
  }
  return [...bySubmission.entries()]
    .map(([id, e]) => ({ id, submittedAt: e.submittedAt, consensus: computeConsensus(e.votes, e.submittedAt, now) }))
    .sort((a, b) => PRIORITY[a.consensus.state] - PRIORITY[b.consensus.state] || a.submittedAt.getTime() - b.submittedAt.getTime());
}
