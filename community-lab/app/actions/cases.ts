"use server";

import { revalidatePath } from "next/cache";
import { requireUser } from "@/lib/supabase";
import { validateAnnotation, validateSubmission, type FieldErrors } from "@/lib/validation";

export type SubmitState =
  | { errors?: FieldErrors; formError?: string; values?: Record<string, string>; done?: false }
  | { done: true; warnings: string[] }
  | undefined;

export type WithdrawState = { error?: string; done?: boolean } | undefined;

export type VoteState =
  | { errors?: FieldErrors; formError?: string; values?: Record<string, string | string[]>; saved?: false }
  | { saved: true; counts: { overall: string; votes: number }[] }
  | undefined;

// Our own triggers raise errors with SQLSTATE P0001 and a readable message (rate limit, own submission, ...).
// Anything else could leak internals, so it gets a generic message.
function dbMessage(error: { code?: string; message: string }): string {
  return error.code === "P0001" ? error.message : "Could not save. Please try again in a moment.";
}

function snapshot(form: FormData): Record<string, string | string[]> {
  const out: Record<string, string | string[]> = {};
  for (const key of new Set(form.keys())) {
    const all = form.getAll(key).map(String);
    out[key] = all.length > 1 ? all : all[0];
  }
  return out;
}

export async function submitText(_prev: SubmitState, form: FormData): Promise<SubmitState> {
  const ctx = await requireUser();
  if (!ctx) return { formError: "The site is not connected to its database yet." };
  const values = Object.fromEntries([...form.entries()].map(([k, v]) => [k, String(v)]));
  const checked = validateSubmission(form);
  if (!checked.ok) return { errors: checked.errors, values };
  const { error } = await ctx.supabase.from("submissions").insert(checked.value);
  if (error) return { formError: dbMessage(error), values };
  return { done: true, warnings: checked.warnings };
}

export async function castVote(_prev: VoteState, form: FormData): Promise<VoteState> {
  const ctx = await requireUser();
  if (!ctx) return { formError: "The site is not connected to its database yet." };
  const id = String(form.get("submission_id") ?? "");
  // The content is read through RLS, so a reviewer can only quote text they are allowed to see.
  const { data: sub } = await ctx.supabase.from("submissions").select("content").eq("id", id).maybeSingle();
  if (!sub) return { formError: "That case is no longer available.", values: snapshot(form) };
  const checked = validateAnnotation(form, sub.content);
  if (!checked.ok) return { errors: checked.errors, values: snapshot(form) };
  const { error } = await ctx.supabase.from("annotations").insert(checked.value);
  if (error) return { formError: dbMessage(error), values: snapshot(form) };
  // Counts are only returned by the database to someone who has already voted on this case.
  const { data: counts } = await ctx.supabase.rpc("vote_summary", { sid: id });
  return { saved: true, counts: (counts ?? []).map((c: { overall: string; votes: number }) => ({ overall: c.overall, votes: Number(c.votes) })) };
}

// A submitter withdraws their own text. The database function lets only the submitter or staff do this, so a forged
// submission id for someone else's text is refused there, not here.
export async function withdrawOwn(_prev: WithdrawState, form: FormData): Promise<WithdrawState> {
  const ctx = await requireUser();
  if (!ctx) return { error: "The site is not connected to its database yet." };
  const { error } = await ctx.supabase.rpc("withdraw_submission", { sid: String(form.get("submission_id") ?? "") });
  if (error) return { error: dbMessage(error) };
  revalidatePath("/mine");
  return { done: true };
}
