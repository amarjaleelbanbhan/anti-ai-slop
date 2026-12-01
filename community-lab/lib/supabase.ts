import { createServerClient } from "@supabase/ssr";
import { cookies } from "next/headers";
import { redirect } from "next/navigation";

// Only the project URL and the PUBLIC key belong here. The service-role key bypasses every rule: never use it in this app.
export function supabaseEnv(): { url: string; key: string } | null {
  const url = process.env.NEXT_PUBLIC_SUPABASE_URL;
  const key = process.env.NEXT_PUBLIC_SUPABASE_PUBLISHABLE_KEY ?? process.env.NEXT_PUBLIC_SUPABASE_ANON_KEY;
  return url && key ? { url, key } : null;
}

export async function createClient() {
  const env = supabaseEnv();
  if (!env) return null;
  const store = await cookies();
  return createServerClient(env.url, env.key, {
    cookies: {
      getAll: () => store.getAll(),
      setAll(list) {
        try {
          for (const { name, value, options } of list) store.set(name, value, options);
        } catch {
          // Expected when called from a Server Component, where cookies are read-only.
          // proxy.ts refreshes the session on every request, so nothing is lost.
        }
      },
    },
  });
}

// For pages that need a signed-in user. Redirects to /login otherwise; returns null if Supabase is not configured.
export async function requireUser() {
  const supabase = await createClient();
  if (!supabase) return null;
  const { data } = await supabase.auth.getUser(); // validated by the Auth server, unlike a cookie read
  if (!data.user) redirect("/login");
  return { supabase, user: data.user };
}

// For staff pages. is_staff() is answered by the database from the staff table, so the app cannot be tricked into
// granting access; the staff-only database functions check it again on every call.
export async function requireStaff() {
  const ctx = await requireUser();
  if (!ctx) return null;
  const { data } = await ctx.supabase.rpc("is_staff");
  return { ...ctx, isStaff: data === true };
}
