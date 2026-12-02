import Link from "next/link";
import { NotConnected } from "@/components/NotConnected";
import { supabaseEnv } from "@/lib/supabase";
import { AuthForm } from "../login/AuthForm";

export const metadata = { title: "Create account - Community Lab" };

export default function SignupPage() {
  return (
    <>
      <h1>Create an account</h1>
      <p className="muted">
        An account lets you submit texts and review other people&apos;s. Reviews are independent: you will not see how
        others voted until you have voted yourself.
      </p>
      {supabaseEnv() ? <AuthForm mode="signup" /> : <NotConnected />}
      <p className="muted">Already have one? <Link href="/login">Sign in</Link>.</p>
    </>
  );
}
