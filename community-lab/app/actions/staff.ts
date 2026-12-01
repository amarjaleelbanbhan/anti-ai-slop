"use server";

import { revalidatePath } from "next/cache";
import { redirect } from "next/navigation";
import { parseAdjudication } from "@/lib/adjudication";
import { requireStaff, requireUser } from "@/lib/supabase";
import type { FieldErrors } from "@/lib/validation";

export type StaffState = { errors?: FieldErrors; formError?: string; values?: Record<string, string | string[]> } | undefined;
export type ReportState = { formError?: string; done?: boolean } | undefined;

// Our own functions raise errors with SQLSTATE P0001 and a readable message ("final labels invalid: ...").
const dbMessage = (e: { code?: string; message: string }) => (e.code === "P0001" ? e.message : "Could not save. Please try again in a moment.");

function snapshot(form: FormData): Record<string, string | string[]> {
  const out: Record<string, string | string[]> = {};
  for (const key of new Set(form.keys())) {
    const all = form.getAll(key).map(String);
    out[key] = all.length > 1 ? all : all[0];
  }
  return out;
}

export async function adjudicate(_prev: StaffState, form: FormData): Promise<StaffState> {
  const ctx = await requireStaff();
  if (!ctx?.isStaff) return { formError: "Only staff can decide cases." };
  const id = String(form.get("submission_id") ?? "");
  const { data: sub } = await ctx.supabase.from("submissions").select("content").eq("id", id).maybeSingle();
  if (!sub) return { formError: "That case is no longer available.", values: snapshot(form) };
  const parsed = parseAdjudication(form, sub.content);
  if (!parsed.ok) return { errors: parsed.errors, values: snapshot(form) };
  const { error } = await ctx.supabase.rpc("adjudicate", parsed.args);
  if (error) return { formError: dbMessage(error), values: snapshot(form) };
  revalidatePath("/staff");
  redirect("/staff");
}

export async function withdrawCase(form: FormData): Promise<void> {
  const ctx = await requireStaff();
  if (!ctx?.isStaff) return;
  await ctx.supabase.rpc("withdraw_submission", { sid: String(form.get("submission_id") ?? "") });
  revalidatePath("/staff");
  redirect("/staff");
}

export async function resolveReport(form: FormData): Promise<void> {
  const ctx = await requireStaff();
  if (!ctx?.isStaff) return;
  await ctx.supabase.rpc("resolve_report", { p_id: String(form.get("report_id") ?? "") });
  revalidatePath("/staff");
}

// Any signed-in reviewer can report a case or an annotation. The database enforces who the reporter is.
export async function reportCase(_prev: ReportState, form: FormData): Promise<ReportState> {
  const ctx = await requireUser();
  if (!ctx) return { formError: "The site is not connected to its database yet." };
  const reason = String(form.get("reason") ?? "").trim();
  if (reason.length < 10) return { formError: "Say what is wrong (at least 10 characters)." };
  const { error } = await ctx.supabase.from("moderation_reports").insert({ submission_id: String(form.get("submission_id") ?? ""), reason });
  if (error) return { formError: "Could not send the report. Please try again in a moment." };
  return { done: true };
}
