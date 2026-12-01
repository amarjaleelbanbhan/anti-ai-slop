// Turns the staff adjudication form into the arguments of the database function adjudicate().
// The database re-checks everything (final_label_problem and the rest) and is the authority; this gives friendlier
// errors earlier.

import { LABELS, POLICY, type Label } from "./consensus";
import { TAG_NAMES } from "./taxonomy";
import type { FieldErrors } from "./validation";

export const DIMENSIONS = [
  "factuality", "relevance", "information_density", "coherence", "specificity",
  "task_fulfilment", "tone_fit", "originality", "evidence_quality",
] as const;
export const DECISIONS = ["approve", "reject", "needs_more_votes"] as const;
export type Decision = (typeof DECISIONS)[number];

export type AdjudicateArgs = {
  p_sid: string;
  p_decision: Decision;
  p_label: Label | null;
  p_notes: string;
  p_severity: number | null;
  p_tags: string[];
  p_dims: Record<string, number> | null;
  p_rationale: string | null;
  p_evidence: string[];
  p_fix: string | null;
};

const FIXED_SEVERITY: Record<Label, number[] | null> = {
  not_slop: [0], borderline: [1], slop: [2, 3], insufficient_context: null, out_of_scope: null,
};
const text = (v: FormDataEntryValue | null) => (typeof v === "string" ? v.trim() : "");

export function parseAdjudication(form: FormData, content: string): { ok: true; args: AdjudicateArgs } | { ok: false; errors: FieldErrors } {
  const errors: FieldErrors = {};
  const decision = text(form.get("decision")) as Decision;
  const notes = text(form.get("notes"));
  if (!DECISIONS.includes(decision)) errors.decision = "Choose a decision.";
  if (notes.length < 10) errors.notes = "Write a note for the record (at least 10 characters).";
  const base: AdjudicateArgs = {
    p_sid: text(form.get("submission_id")), p_decision: decision, p_label: null, p_notes: notes, p_severity: null,
    p_tags: [], p_dims: null, p_rationale: null, p_evidence: [], p_fix: null,
  };
  if (decision !== "approve") return Object.keys(errors).length ? { ok: false, errors } : { ok: true, args: base };

  const label = text(form.get("final_label")) as Label;
  const tags = form.getAll("final_tags").map(String);
  const rationale = text(form.get("final_rationale"));
  const fix = text(form.get("final_fix"));
  const quote = text(form.get("final_evidence"));
  if (!LABELS.includes(label)) errors.final_label = "Choose the final label.";
  if (tags.some((t) => !TAG_NAMES.includes(t))) errors.final_tags = "Unknown problem tag.";
  const needsTags = label === "slop" || label === "borderline";
  if (needsTags && !tags.length) errors.final_tags = "Pick at least one problem tag for this label.";
  if (LABELS.includes(label) && !needsTags && tags.length) errors.final_tags = "This label must not carry problem tags.";
  if (rationale.split(/\s+/).filter(Boolean).length < POLICY.MIN_RATIONALE_WORDS) {
    errors.final_rationale = `Write the rationale in at least ${POLICY.MIN_RATIONALE_WORDS} words.`;
  }
  if (needsTags && !fix) errors.final_fix = "A suggested fix is required for this label.";
  if (quote && !content.includes(quote)) errors.final_evidence = "The quote must be copied exactly from the text.";

  const dims: Record<string, number> = {};
  for (const d of DIMENSIONS) {
    const raw = text(form.get(`dim_${d}`));
    if (raw === "") continue;
    const n = Number(raw);
    if (![0, 1, 2, 3].includes(n)) errors[`dim_${d}`] = "Use 0, 1, 2, 3 or leave it empty.";
    else dims[d] = n;
  }
  if (label === "slop" && !Object.values(dims).some((n) => n >= 2)) errors.dims = "For slop, score at least one dimension 2 or more.";
  if (label === "not_slop" && Object.values(dims).some((n) => n >= 2)) errors.dims = "For not_slop, no dimension may score 2 or more.";

  const fixed = LABELS.includes(label) ? FIXED_SEVERITY[label] : null;
  let severity: number | null = null;
  if (fixed) {
    severity = fixed.length === 1 ? fixed[0] : Number(text(form.get("final_severity")));
    if (!fixed.includes(severity)) errors.final_severity = "Choose severity 2 or 3 for slop.";
  }
  if (Object.keys(errors).length) return { ok: false, errors };
  return {
    ok: true,
    args: { ...base, p_label: label, p_severity: severity, p_tags: tags, p_dims: dims, p_rationale: rationale, p_evidence: quote ? [quote] : [], p_fix: fix || null },
  };
}
