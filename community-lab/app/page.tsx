import Link from "next/link";
import { NotConnected } from "@/components/NotConnected";
import { supabaseEnv } from "@/lib/supabase";

export default function Home() {
  return (
    <>
      <h1>Community Lab</h1>
      <p>
        Is this text good enough for what it is for? Review real texts against the standard of their purpose, and help
        build an open, human-labelled dataset for Anti-AI-Slop.
      </p>
      {supabaseEnv() ? null : <NotConnected />}
      <section className="panel">
        <h2>How it works</h2>
        <ol>
          <li><strong>Open a case.</strong> You see a text, what it is for, and who reads it.</li>
          <li><strong>Give your verdict, alone.</strong> You cannot see other votes until you have cast yours.</li>
          <li><strong>Back it with evidence.</strong> Quote the exact words and explain the failure, or say it holds up.</li>
          <li><strong>Staff decide.</strong> Votes are evidence, not an automatic ruling. Disagreement is kept, not averaged away.</li>
        </ol>
        <p>
          You earn rank, streaks and badges for careful work. Nothing is awarded for agreeing with the majority. Saying
          &quot;I can&apos;t judge this&quot; is always a legitimate answer.
        </p>
        <Link className="button" href="/label">Open the case desk</Link>{" "}
        <Link className="button secondary" href="/submit">Submit a text</Link>
      </section>
      <section className="panel">
        <h2>What this is not</h2>
        <p>
          It does not decide whether a human or an AI wrote something. Good AI-assisted work is fine, and careless
          human work can fail. Only submit text you may legally share, with no personal data or secrets.
        </p>
      </section>
    </>
  );
}
