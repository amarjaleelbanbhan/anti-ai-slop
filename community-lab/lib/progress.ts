// The game layer: ranks, a daily streak and badges, computed from a reviewer's OWN annotations only.
//
// Design rule (docs/COMMUNITY-LAB-ARCHITECTURE.md §2): nothing here may reward agreeing with other reviewers,
// and nothing may depend on which verdict someone chose. Rewards are for doing the work carefully: reviewing,
// quoting evidence, and saying "I can't judge this" when that is true. Reward counts are capped or one-off so
// that a verdict cannot be farmed.

export type OwnAnnotation = { createdAt: Date; overall: string; evidenceCount: number };

export const RANKS = [
  { name: "Trainee", from: 0 },
  { name: "Reviewer", from: 1 },
  { name: "Case worker", from: 10 },
  { name: "Senior reviewer", from: 30 },
  { name: "Lead reviewer", from: 100 },
] as const;

export type Progress = {
  reviews: number;
  withEvidence: number;
  streakDays: number;
  rank: string;
  nextRank: { name: string; reviewsNeeded: number } | null;
  badges: { id: string; name: string; earned: boolean; how: string }[];
};

const DAY = 86_400_000;
const dayNumber = (d: Date) => Math.floor(d.getTime() / DAY); // UTC days, so the result does not depend on a time zone

export function streak(dates: Date[], now: Date): number {
  const days = new Set(dates.map(dayNumber));
  let day = dayNumber(now);
  if (!days.has(day)) day -= 1; // a streak survives until the end of the day after the last review
  let n = 0;
  while (days.has(day)) {
    n += 1;
    day -= 1;
  }
  return n;
}

export function computeProgress(annotations: OwnAnnotation[], now: Date = new Date()): Progress {
  const reviews = annotations.length;
  const withEvidence = annotations.filter((a) => a.evidenceCount > 0).length;
  const streakDays = streak(annotations.map((a) => a.createdAt), now);
  const rankIndex = RANKS.reduce((acc, r, i) => (reviews >= r.from ? i : acc), 0);
  const next = RANKS[rankIndex + 1];
  const badges = [
    { id: "first", name: "First case closed", earned: reviews >= 1, how: "Review one case." },
    { id: "ten", name: "Ten cases", earned: reviews >= 10, how: "Review ten cases." },
    { id: "evidence", name: "Evidence hunter", earned: withEvidence >= 10, how: "Quote exact evidence in ten reviews." },
    {
      id: "limits",
      name: "Knows its limits",
      earned: annotations.some((a) => a.overall === "insufficient_context"),
      how: 'Answer "not enough context" once, when it is true. Awarded once; repeating it earns nothing more.',
    },
    { id: "streak", name: "Seven-day streak", earned: streakDays >= 7, how: "Review at least one case on seven days in a row." },
  ];
  return {
    reviews, withEvidence, streakDays, rank: RANKS[rankIndex].name,
    nextRank: next ? { name: next.name, reviewsNeeded: next.from - reviews } : null,
    badges,
  };
}
