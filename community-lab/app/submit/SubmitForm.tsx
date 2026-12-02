"use client";

import { useActionState } from "react";
import { submitText, type SubmitState } from "@/app/actions/cases";
import { DOMAINS } from "@/lib/taxonomy";
import { RIGHTS, RIGHTS_TEXT } from "@/lib/validation";

function Err({ id, text }: { id: string; text?: string }) {
  return text ? <p className="error" id={id} role="alert">{text}</p> : null;
}

export function SubmitForm() {
  const [state, action, pending] = useActionState<SubmitState, FormData>(submitText, undefined);
  if (state?.done) {
    return (
      <div className="ok" role="status">
        <strong>Thank you. Your text is now in the review queue.</strong>
        {state.warnings.map((w) => <p key={w}>{w}</p>)}
        <p>You can withdraw it at any time from <a href="/mine">My submissions</a>. Withdrawn texts disappear straight away and are left out of future releases.</p>
        <a className="button" href="/submit">Submit another</a>
      </div>
    );
  }
  const errors = state?.errors ?? {};
  const v = state?.values ?? {};
  return (
    <form action={action} noValidate>
      <div className="notice">
        <strong>Before you submit:</strong> do not paste personal data, passwords, keys, confidential business
        information or private conversations. Obvious secrets are blocked. Only text you may legally share belongs here. English texts only for now.
      </div>
      {state?.formError ? <p className="error" role="alert">{state.formError}</p> : null}

      <label htmlFor="content">The text <span className="hint">Paste it exactly as it appears. 20 to 20,000 characters.</span></label>
      <textarea id="content" name="content" defaultValue={v.content} aria-describedby="content-err" required />
      <Err id="content-err" text={errors.content} />

      <label htmlFor="domain">What kind of text is it?</label>
      <select id="domain" name="domain" defaultValue={v.domain ?? ""} required>
        <option value="" disabled>Choose one</option>
        {DOMAINS.map((d) => <option key={d} value={d}>{d.replaceAll("_", " ")}</option>)}
      </select>
      <Err id="domain-err" text={errors.domain} />

      <label htmlFor="purpose">What is it for, and who reads it? <span className="hint">Quality is judged against this. Example: &quot;README intro for beginners&quot;.</span></label>
      <input id="purpose" name="purpose" type="text" defaultValue={v.purpose} required />
      <Err id="purpose-err" text={errors.purpose} />

      <label htmlFor="task_context">Anything else a reviewer needs? <span className="hint">Optional: the request it answers, the audience, the rules it had to follow.</span></label>
      <textarea id="task_context" name="task_context" defaultValue={v.task_context} />

      <fieldset>
        <legend>Why may this text be shared?</legend>
        {RIGHTS.map((r) => (
          <label key={r} className="choice">
            <input type="radio" name="rights" value={r} defaultChecked={v.rights === r} required />
            <span>{RIGHTS_TEXT[r]}</span>
          </label>
        ))}
        <Err id="rights-err" text={errors.rights} />
        <label htmlFor="permission_basis">Who gave permission, and how? <span className="hint">Example: &quot;I wrote it for my own project in 2026.&quot;</span></label>
        <input id="permission_basis" name="permission_basis" type="text" defaultValue={v.permission_basis} required />
        <Err id="permission-err" text={errors.permission_basis} />
        <label htmlFor="source_url">Web address of the source <span className="hint">Optional. Shown as plain text, never fetched.</span></label>
        <input id="source_url" name="source_url" type="url" defaultValue={v.source_url} />
        <Err id="url-err" text={errors.source_url} />
        <label htmlFor="source_license">Licence <span className="hint">Optional, for example CC BY 4.0.</span></label>
        <input id="source_license" name="source_license" type="text" defaultValue={v.source_license} />
      </fieldset>

      <fieldset>
        <legend>Consent (both required)</legend>
        <label className="choice">
          <input type="checkbox" name="consent_public_display" defaultChecked={v.consent_public_display === "on"} />
          <span>Approved records may be shown publicly in the Explorer.</span>
        </label>
        <Err id="display-err" text={errors.consent_public_display} />
        <label className="choice">
          <input type="checkbox" name="consent_dataset_use" defaultChecked={v.consent_dataset_use === "on"} />
          <span>Approved records may be released in the open dataset under CC BY 4.0.</span>
        </label>
        <Err id="dataset-err" text={errors.consent_dataset_use} />
      </fieldset>

      <button type="submit" disabled={pending}>{pending ? "Submitting…" : "Submit for review"}</button>
    </form>
  );
}
