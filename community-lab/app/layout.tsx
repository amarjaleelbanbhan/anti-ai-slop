import type { Metadata } from "next";
import Link from "next/link";
import { signOut } from "@/app/actions/auth";
import { createClient } from "@/lib/supabase";
import "./globals.css";

export const metadata: Metadata = {
  title: "Anti-AI-Slop Community Lab",
  description: "Review real texts against the standard of their purpose. Open dataset, independent votes.",
};

export default async function RootLayout({ children }: LayoutProps<"/">) {
  const supabase = await createClient();
  const user = supabase ? (await supabase.auth.getUser()).data.user : null;
  const isStaff = supabase && user ? (await supabase.rpc("is_staff")).data === true : false;
  return (
    <html lang="en">
      <body>
        <a className="skip" href="#main">Skip to content</a>
        <header className="site">
          <Link href="/" className="brand">Community Lab</Link>
          <nav aria-label="Main">
            <Link href="/label">Case desk</Link>
            <Link href="/submit">Submit a text</Link>
            {user ? <Link href="/mine">My submissions</Link> : null}
            <Link href="/explore">Explorer</Link>
            {isStaff ? <Link href="/staff">Staff</Link> : null}
            {user ? (
              <form action={signOut}><button type="submit" className="link">Sign out</button></form>
            ) : (
              <Link href="/login">Sign in</Link>
            )}
          </nav>
        </header>
        <main id="main">{children}</main>
        <footer className="site">
          <p>Part of <a href="https://github.com/amarjaleelbanbhan/anti-ai-slop">Anti-AI-Slop</a>. This site judges the quality of a text against its purpose. It never guesses who or what wrote it.</p>
        </footer>
      </body>
    </html>
  );
}
