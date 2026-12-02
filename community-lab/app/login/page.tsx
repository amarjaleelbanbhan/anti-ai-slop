import Link from "next/link";
import { NotConnected } from "@/components/NotConnected";
import { supabaseEnv } from "@/lib/supabase";
import { AuthForm } from "./AuthForm";

export const metadata = { title: "Sign in - Community Lab" };

export default function LoginPage() {
  return (
    <>
      <h1>Sign in</h1>
      {supabaseEnv() ? <AuthForm mode="signin" /> : <NotConnected />}
      <p className="muted">
        New here? <Link href="/signup">Create an account</Link>. We store your email and a hashed password, nothing else.
        New accounts can vote after 24 hours.
      </p>
    </>
  );
}
