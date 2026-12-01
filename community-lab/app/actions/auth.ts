"use server";

import { redirect } from "next/navigation";
import { createClient } from "@/lib/supabase";

export type AuthState = { error?: string; message?: string } | undefined;

function credentials(form: FormData): { email: string; password: string } | { error: string } {
  const email = String(form.get("email") ?? "").trim();
  const password = String(form.get("password") ?? "");
  if (!/^\S+@\S+\.\S+$/.test(email)) return { error: "Enter a valid email address." };
  if (password.length < 8) return { error: "Use a password of at least 8 characters." };
  return { email, password };
}

export async function signIn(_prev: AuthState, form: FormData): Promise<AuthState> {
  const c = credentials(form);
  if ("error" in c) return c;
  const supabase = await createClient();
  if (!supabase) return { error: "The site is not connected to its database yet." };
  const { error } = await supabase.auth.signInWithPassword(c);
  if (error) return { error: "Email or password is wrong." }; // one message for both, so it does not reveal which accounts exist
  redirect("/label");
}

export async function signUp(_prev: AuthState, form: FormData): Promise<AuthState> {
  const c = credentials(form);
  if ("error" in c) return c;
  const supabase = await createClient();
  if (!supabase) return { error: "The site is not connected to its database yet." };
  const { data, error } = await supabase.auth.signUp(c);
  if (error) return { error: error.message };
  if (data.session) redirect("/label");
  return { message: "Check your email to confirm your account, then sign in." };
}

export async function signOut() {
  const supabase = await createClient();
  if (supabase) await supabase.auth.signOut();
  redirect("/");
}
