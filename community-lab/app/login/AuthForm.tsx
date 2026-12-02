"use client";

import { useActionState } from "react";
import { signIn, signUp, type AuthState } from "@/app/actions/auth";

export function AuthForm({ mode }: { mode: "signin" | "signup" }) {
  const [state, action, pending] = useActionState<AuthState, FormData>(mode === "signin" ? signIn : signUp, undefined);
  return (
    <form action={action} noValidate>
      <label htmlFor="email">Email</label>
      <input id="email" name="email" type="email" autoComplete="email" required />
      <label htmlFor="password">
        Password <span className="hint">At least 8 characters.</span>
      </label>
      <input id="password" name="password" type="password" autoComplete={mode === "signin" ? "current-password" : "new-password"} required minLength={8} />
      <p className="error" role="alert" aria-live="polite">{state?.error}</p>
      {state?.message ? <p className="ok" role="status">{state.message}</p> : null}
      <button type="submit" disabled={pending}>{mode === "signin" ? "Sign in" : "Create account"}</button>
    </form>
  );
}
