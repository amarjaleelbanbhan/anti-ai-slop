// What a submitter sees about their own submissions, and when they may withdraw one.
// The database decides (withdraw_submission only lets the submitter or staff act); this only shapes the page.

export type Status = "open" | "approved" | "rejected" | "withdrawn";

export const STATUS_TEXT: Record<Status, string> = {
  open: "In the review queue",
  approved: "Approved: shown in the Explorer",
  rejected: "Not accepted into the dataset",
  withdrawn: "Withdrawn: hidden, and left out of future releases",
};

// A rejected or already withdrawn submission has nothing left to withdraw.
export function canWithdraw(status: string): boolean {
  return status === "open" || status === "approved";
}

export function snippet(text: string, max = 160): string {
  const flat = text.replace(/\s+/g, " ").trim();
  return flat.length <= max ? flat : `${flat.slice(0, max - 1).trimEnd()}…`;
}
