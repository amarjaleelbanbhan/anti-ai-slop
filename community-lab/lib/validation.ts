// Form validation that gives friendly messages before a request reaches the database.
// The database enforces the same rules (supabase/migrations) and is the authority; this file never replaces it.

import { LABELS, POLICY, type Label } from "./consensus";
import { screenText } from "./screening";
import { DOMAINS, TAG_NAMES } from "./taxonomy";

export type FieldErrors = Record<string, string>;

export const RIGHTS = ["owns_content", "cc_licensed", "public_domain", "quoted_with_permission"] as const;
export type Rights = (typeof RIGHTS)[number];
export const RIGHTS_TEXT: Record<Rights, string> = {
  owns_content: "I wrote it, or I own it",
  cc_licensed: "It has an open licence (for example CC BY) that allows reuse",
  public_domain: "It is in the public domain",
  quoted_with_permission: "I have the owner's written permission",
};

export const CONFIDENCE = ["low", "medium", "high"] as const;
export type Confidence = (typeof CONFIDENCE)[number];

const text = (v: FormDataEntryValue | null) => (typeof v === "string" ? v.trim() : "");
const words = (s: string) => s.split(/\s+/).filter(Boolean).length;

export type SubmissionInput = {
  content: string;
  domain: string;
  purpose: string;
  task_context: string | null;
  source_url: string | null;
  source_license: string | null;
  rights: Rights;
  permission_basis: string;
  consent_public_display: true;
  consent_dataset_use: true;
};

export function validateSubmission(form: FormData): { ok: true; value: SubmissionInput; warnings: string[] } | { ok: false; errors: FieldErrors } {
  const errors: FieldErrors = {};
  const content = text(form.get("content"));
  const domain = text(form.get("domain"));
  const purpose = text(form.get("purpose"));
  const rights = text(form.get("rights"));
  const permission = text(form.get("permission_basis"));
  const url = text(form.get("source_url"));

  if (content.length < 20) errors.content = "Paste at least 20 characters of the text.";
  else if (content.length > 20000) errors.content = "The text is too long (limit 20,000 characters).";
  if (!(DOMAINS as readonly string[]).includes(domain)) errors.domain = "Choose what kind of text this is.";
  if (purpose.length < 10) errors.purpose = "Say what the text is for and who reads it (at least 10 characters).";
  if (!(RIGHTS as readonly string[]).includes(rights)) errors.rights = "Say why you may share this text.";
  if (permission.length < 10) errors.permission_basis = "Explain who gave permission, and how (at least 10 characters).";
  if (url && !/^https?:\/\/\S+$/.test(url)) errors.source_url = "Use a full web address starting with http:// or https://, or leave it empty.";
  if (form.get("consent_public_display") !== "on") errors.consent_public_display = "You must agree to public display of approved records.";
  if (form.get("consent_dataset_use") !== "on") errors.consent_dataset_use = "You must agree to the text being used in the open dataset.";

  const secrets = screenText([content, purpose, text(form.get("task_context"))].join("\n")).filter((f) => f.severity === "block");
  if (secrets.length) errors.content = `The text ${secrets[0].message}. Remove it and submit again. Never submit secrets.`;
  if (Object.keys(errors).length) return { ok: false, errors };

  const warnings = screenText(content).filter((f) => f.severity === "warn").map((f) => `The text ${f.message}. Staff will check it before anything is published.`);
  return {
    ok: true,
    warnings,
    value: {
      content, domain, purpose,
      task_context: text(form.get("task_context")) || null,
      source_url: url || null,
      source_license: text(form.get("source_license")) || null,
      rights: rights as Rights,
      permission_basis: permission,
      consent_public_display: true,
      consent_dataset_use: true,
    },
  };
}

export type AnnotationInput = {
  submission_id: string;
  overall: Label;
  severity: number | null;
  issue_tags: string[];
  rationale: string;
  evidence_quotes: string[];
  suggested_fix: string | null;
  confidence: Confidence;
};

const SEVERITY: Record<Label, number[] | null> = {
  not_slop: [0], borderline: [1], slop: [2, 3], insufficient_context: null, out_of_scope: null,
};

export function validateAnnotation(form: FormData, content: string): { ok: true; value: AnnotationInput } | { ok: false; errors: FieldErrors } {
  const errors: FieldErrors = {};
  const overall = text(form.get("overall")) as Label;
  const rationale = text(form.get("rationale"));
  const fix = text(form.get("suggested_fix"));
  const confidence = text(form.get("confidence")) as Confidence;
  const tags = form.getAll("issue_tags").map((t) => String(t));
  const quote = text(form.get("evidence_quote"));
  const sev = SEVERITY[overall];

  if (!LABELS.includes(overall)) errors.overall = "Choose a verdict.";
  if (words(rationale) < POLICY.MIN_RATIONALE_WORDS) errors.rationale = `Explain your verdict in at least ${POLICY.MIN_RATIONALE_WORDS} words: the standard, what failed, why it matters.`;
  if (!(CONFIDENCE as readonly string[]).includes(confidence)) errors.confidence = "Say how sure you are.";
  if (tags.some((t) => !TAG_NAMES.includes(t))) errors.issue_tags = "Unknown problem tag.";
  // Same rule as the database and tools/dataset/validate_dataset.py: tags go with a problem verdict, and only with one.
  if ((overall === "slop" || overall === "borderline") && !tags.length) errors.issue_tags = "Pick at least one problem tag for this verdict.";
  if ((overall === "not_slop" || overall === "insufficient_context" || overall === "out_of_scope") && tags.length) {
    errors.issue_tags = "Problem tags belong only with a \"partly\" or \"fails its purpose\" verdict.";
  }
  if (quote && !content.includes(quote)) errors.evidence_quote = "The quote must be copied exactly from the text.";
  if ((overall === "slop" || overall === "borderline") && !fix) errors.suggested_fix = "Say how the text could be fixed.";

  let severity: number | null = null;
  if (sev) {
    const raw = Number(text(form.get("severity")));
    severity = sev.length === 1 ? sev[0] : raw;
    if (!sev.includes(severity)) errors.severity = "Choose a severity: 2 (serious) or 3 (severe).";
  }
  if (Object.keys(errors).length) return { ok: false, errors };
  return {
    ok: true,
    value: {
      submission_id: text(form.get("submission_id")), overall, severity, issue_tags: tags, rationale,
      evidence_quotes: quote ? [quote] : [], suggested_fix: fix || null, confidence,
    },
  };
}
