"use client";

import { useActionState } from "react";
import { withdrawOwn, type WithdrawState } from "@/app/actions/cases";

export function WithdrawForm({ submissionId, approved }: { submissionId: string; approved: boolean }) {
  const [state, action, pending] = useActionState<WithdrawState, FormData>(withdrawOwn, undefined);
  if (state?.done) return <p className="ok" role="status">Withdrawn. It is hidden now.</p>;
  return (
    <details>
      <summary>Withdraw this text</summary>
      <form action={action}>
        <input type="hidden" name="submission_id" value={submissionId} />
        <p>
          It will be hidden straight away, including from the Explorer, and left out of every future dataset release.
          {approved ? " If it is already in a published release, that release is only changed by a documented takedown (see SECURITY.md)." : ""}
        </p>
        <p className="error" role="alert" aria-live="polite">{state?.error}</p>
        <button type="submit" className="secondary" disabled={pending}>{pending ? "Withdrawing…" : "Yes, withdraw it"}</button>
      </form>
    </details>
  );
}
