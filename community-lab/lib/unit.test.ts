import { readFileSync } from "node:fs";
import { join } from "node:path";
import { describe, expect, it } from "vitest";
import { computeProgress, streak } from "./progress";
import { screenText } from "./screening";
import { DOMAINS, TAGS } from "./taxonomy";
import { validateAnnotation, validateSubmission } from "./validation";

function form(fields: Record<string, string | string[]>): FormData {
  const f = new FormData();
  for (const [k, v] of Object.entries(fields)) for (const x of Array.isArray(v) ? v : [v]) f.append(k, x);
  return f;
}

const CONTENT = "Our robust platform empowers teams to unlock their full potential every day.";
const RATIONALE = "Names no feature or user, so a reader learns nothing about the product from this copy.";
const GOOD_SUBMISSION = {
  content: CONTENT, domain: "marketing_copy", purpose: "Landing page hero for a note-taking app.", rights: "owns_content",
  permission_basis: "I wrote this text myself.", consent_public_display: "on", consent_dataset_use: "on",
};
const GOOD_ANNOTATION = {
  submission_id: "s1", overall: "slop", severity: "2", issue_tags: ["generic_content"], rationale: RATIONALE,
  evidence_quote: "unlock their full potential", suggested_fix: "Say what the product does.", confidence: "high",
};

describe("taxonomy copy", () => {
  it("matches data/schema/taxonomy.json", () => {
    const tax = JSON.parse(readFileSync(join(__dirname, "..", "..", "data", "schema", "taxonomy.json"), "utf8"));
    expect([...DOMAINS].sort()).toEqual(Object.keys(tax.domains).sort());
    expect(Object.keys(TAGS).sort()).toEqual(Object.keys(tax.tags).sort());
    for (const [k, v] of Object.entries<{ definition: string; counterexample: string }>(tax.tags)) {
      expect(TAGS[k]).toEqual({ definition: v.definition, counterexample: v.counterexample });
    }
  });
});

describe("screening", () => {
  it.each([
    ["-----BEGIN RSA PRIVATE KEY-----", "secret_private_key", "block"],
    ["key AKIAABCDEFGHIJKLMNOP here", "secret_aws_key", "block"],
    ["password = hunter2hunter2hunter2", "secret_assignment", "block"],
    ["mail me at jane.doe@gmail.com", "pii_email", "warn"],
    ["call 555-123-4567 today", "pii_phone", "warn"],
    ["server at 192.168.1.20", "pii_ipv4", "warn"],
  ])("flags %s", (text, code, severity) => {
    expect(screenText(text)).toEqual([expect.objectContaining({ code, severity })]);
  });
  it("leaves ordinary prose and example.com addresses alone", () => {
    expect(screenText("Write to help@example.com. Our password policy requires a long passphrase.")).toEqual([]);
    expect(screenText(CONTENT)).toEqual([]);
  });
});

describe("validateSubmission", () => {
  it("accepts a complete submission", () => {
    const r = validateSubmission(form(GOOD_SUBMISSION));
    expect(r.ok).toBe(true);
  });
  it.each([
    [{ content: "short" }, "content"],
    [{ domain: "poetry" }, "domain"],
    [{ purpose: "x" }, "purpose"],
    [{ rights: "scraped" }, "rights"],
    [{ permission_basis: "ok" }, "permission_basis"],
    [{ source_url: "javascript:alert(1)" }, "source_url"],
    [{ consent_dataset_use: "off" }, "consent_dataset_use"],
    [{ consent_public_display: "" }, "consent_public_display"],
  ])("rejects %j", (change, field) => {
    const r = validateSubmission(form({ ...GOOD_SUBMISSION, ...change }));
    expect(r.ok).toBe(false);
    if (!r.ok) expect(Object.keys(r.errors)).toContain(field);
  });
  it("blocks secrets but only warns about personal data", () => {
    const secret = validateSubmission(form({ ...GOOD_SUBMISSION, content: CONTENT + " token: abcdefghijklmnopqrstuv" }));
    expect(secret.ok).toBe(false);
    const pii = validateSubmission(form({ ...GOOD_SUBMISSION, content: CONTENT + " Contact jane.doe@gmail.com" }));
    expect(pii.ok && pii.warnings).toHaveLength(1);
  });
});

describe("validateAnnotation", () => {
  it("accepts a complete annotation", () => {
    const r = validateAnnotation(form(GOOD_ANNOTATION), CONTENT);
    expect(r.ok && r.value).toMatchObject({ overall: "slop", severity: 2, evidence_quotes: ["unlock their full potential"] });
  });
  it.each([
    [{ overall: "great" }, "overall"],
    [{ rationale: "too short" }, "rationale"],
    [{ evidence_quote: "text that is not in the content" }, "evidence_quote"],
    [{ issue_tags: ["made_up"] }, "issue_tags"],
    [{ severity: "1" }, "severity"],
    [{ suggested_fix: "" }, "suggested_fix"],
    [{ confidence: "sure" }, "confidence"],
  ])("rejects %j", (change, field) => {
    const r = validateAnnotation(form({ ...GOOD_ANNOTATION, ...change }), CONTENT);
    expect(r.ok).toBe(false);
    if (!r.ok) expect(Object.keys(r.errors)).toContain(field);
  });
  it("sets severity from the verdict where it is fixed, and allows no severity for the context verdicts", () => {
    const ns = validateAnnotation(form({ ...GOOD_ANNOTATION, overall: "not_slop", issue_tags: [], suggested_fix: "", severity: "" }), CONTENT);
    expect(ns.ok && ns.value).toMatchObject({ severity: 0, issue_tags: [], suggested_fix: null });
    const ic = validateAnnotation(form({ ...GOOD_ANNOTATION, overall: "insufficient_context", issue_tags: [], suggested_fix: "", severity: "" }), CONTENT);
    expect(ic.ok && ic.value.severity).toBeNull();
  });
  it.each([
    ["slop with no tag", { overall: "slop", issue_tags: [] }],
    ["borderline with no tag", { overall: "borderline", severity: "1", issue_tags: [] }],
    ["insufficient_context with a tag", { overall: "insufficient_context", severity: "", suggested_fix: "" }],
    ["out_of_scope with a tag", { overall: "out_of_scope", severity: "", suggested_fix: "" }],
  ])("enforces the tag rule: %s", (_name, change) => {
    const r = validateAnnotation(form({ ...GOOD_ANNOTATION, ...change }), CONTENT);
    expect(r.ok).toBe(false);
    if (!r.ok) expect(Object.keys(r.errors)).toContain("issue_tags");
  });
  it("rejects problem tags on a text with no problem", () => {
    const r = validateAnnotation(form({ ...GOOD_ANNOTATION, overall: "not_slop", suggested_fix: "" }), CONTENT);
    expect(r.ok).toBe(false);
  });
});

describe("progress (the game layer)", () => {
  const NOW = new Date("2026-12-10T12:00:00Z");
  const day = (n: number) => new Date(NOW.getTime() - n * 86_400_000);
  const a = (n: number, overall = "slop", evidenceCount = 0) => ({ createdAt: day(n), overall, evidenceCount });

  it("starts as a trainee with no badges", () => {
    const p = computeProgress([], NOW);
    expect(p).toMatchObject({ reviews: 0, rank: "Trainee", streakDays: 0, nextRank: { name: "Reviewer", reviewsNeeded: 1 } });
    expect(p.badges.some((b) => b.earned)).toBe(false);
  });
  it("ranks up by number of reviews", () => {
    expect(computeProgress(Array.from({ length: 10 }, () => a(0)), NOW)).toMatchObject({ rank: "Case worker", nextRank: { name: "Senior reviewer", reviewsNeeded: 20 } });
    expect(computeProgress(Array.from({ length: 100 }, () => a(0)), NOW)).toMatchObject({ rank: "Lead reviewer", nextRank: null });
  });
  it("counts consecutive days, surviving until the end of the next day", () => {
    expect(streak([day(0), day(1), day(2)], NOW)).toBe(3);
    expect(streak([day(1), day(2)], NOW)).toBe(2); // not reviewed yet today
    expect(streak([day(2), day(3)], NOW)).toBe(0); // gap of a full day
    expect(streak([day(0), day(2)], NOW)).toBe(1);
  });
  it("awards the limits badge once and never because of which verdict was popular", () => {
    const p = computeProgress([a(0, "insufficient_context")], NOW);
    expect(p.badges.find((b) => b.id === "limits")?.earned).toBe(true);
    expect(computeProgress([a(0, "slop")], NOW).badges.find((b) => b.id === "limits")?.earned).toBe(false);
  });
  it("is independent of the verdict chosen: the same reviews as not_slop or slop give the same progress", () => {
    const slop = computeProgress(Array.from({ length: 12 }, (_, i) => a(i % 3, "slop", 1)), NOW);
    const clean = computeProgress(Array.from({ length: 12 }, (_, i) => a(i % 3, "not_slop", 1)), NOW);
    expect(slop).toEqual(clean);
  });
  it("evidence hunter needs ten reviews that quote evidence", () => {
    const nine = computeProgress(Array.from({ length: 9 }, () => a(0, "slop", 1)), NOW);
    const ten = computeProgress(Array.from({ length: 10 }, () => a(0, "slop", 1)), NOW);
    expect(nine.badges.find((b) => b.id === "evidence")?.earned).toBe(false);
    expect(ten.badges.find((b) => b.id === "evidence")?.earned).toBe(true);
  });
});
