"use client";

import { useActionState } from "react";
import { reportCase, type ReportState } from "@/app/actions/staff";

export function ReportForm({ submissionId }: { submissionId: string }) {
  const [state, action, pending] = useActionState<ReportState, FormData>(reportCase, undefined);
  if (state?.done) return <p className="ok" role="status">Thank you. Staff will look at this case.</p>;
  return (
    <details>
      <summary>Report a problem with this case</summary>
      <form action={action} noValidate>
        <input type="hidden" name="submission_id" value={submissionId} />
        <label htmlFor="reason">What is wrong? <span className="hint">For example personal data, a secret, copied text, or something that does not belong here.</span></label>
        <textarea id="reason" name="reason" required />
        <p className="error" role="alert" aria-live="polite">{state?.formError}</p>
        <button type="submit" className="secondary" disabled={pending}>Send report</button>
      </form>
    </details>
  );
}
