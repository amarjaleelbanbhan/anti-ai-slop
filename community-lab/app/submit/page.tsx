import { NotConnected } from "@/components/NotConnected";
import { requireUser } from "@/lib/supabase";
import { SubmitForm } from "./SubmitForm";

export const metadata = { title: "Submit a text - Community Lab" };
export const dynamic = "force-dynamic"; // per-user; never prerender

export default async function SubmitPage() {
  const ctx = await requireUser();
  return (
    <>
      <h1>Submit a text</h1>
      <p className="muted">
        Share a real text so others can review it against its purpose. It could be good or bad: both are useful.
        Reviewers vote independently, and staff decide what enters the dataset.
      </p>
      {ctx ? <SubmitForm /> : <NotConnected />}
    </>
  );
}
