"use client";

import { useActionState } from "react";
import { adjudicate, type StaffState } from "@/app/actions/staff";
import { DIMENSIONS } from "@/lib/adjudication";
import { LABELS } from "@/lib/consensus";
import { TAGS } from "@/lib/taxonomy";

const pretty = (s: string) => s.replaceAll("_", " ");
const Err = ({ text }: { text?: string }) => (text ? <p className="error" role="alert">{text}</p> : null);

export function AdjudicateForm({ submissionId }: { submissionId: string }) {
  const [state, action, pending] = useActionState<StaffState, FormData>(adjudicate, undefined);
  const e = state?.errors ?? {};
  const v = state?.values ?? {};
  const str = (k: string) => String(v[k] ?? "");
  return (
    <form action={action} noValidate>
      <input type="hidden" name="submission_id" value={submissionId} />
      {state?.formError ? <p className="error" role="alert">{state.formError}</p> : null}

      <fieldset>
        <legend>Decision</legend>
        {[
          ["approve", "Approve: it may enter the dataset", "Needs the final labels below. The database refuses an approval the dataset validator would reject."],
          ["needs_more_votes", "Needs more votes", "Keeps the case open."],
          ["reject", "Reject", "Closes the case. It will not be exported."],
        ].map(([value, title, text]) => (
          <label key={value} className="choice">
            <input type="radio" name="decision" value={value} defaultChecked={str("decision") === value} required />
            <span><strong>{title}</strong>{text}</span>
          </label>
        ))}
        <Err text={e.decision} />
      </fieldset>

      <label htmlFor="notes">Note for the record <span className="hint">Shown publicly in the Explorer if you approve. At least 10 characters.</span></label>
      <textarea id="notes" name="notes" defaultValue={str("notes")} required />
      <Err text={e.notes} />

      <h2>Final labels (approval only)</h2>
      <label htmlFor="final_label">Final label</label>
      <select id="final_label" name="final_label" defaultValue={str("final_label")}>
        <option value="">Choose one</option>
        {LABELS.filter((l) => l !== "insufficient_context" && l !== "out_of_scope").map((l) => <option key={l} value={l}>{pretty(l)}</option>)}
      </select>
      <p className="hint">Context and out-of-scope verdicts are feedback only and are never exported, so they are rejected rather than approved.</p>
      <Err text={e.final_label} />

      <label htmlFor="final_severity">Severity <span className="hint">Only for slop: 2 serious, 3 severe. The other labels fix it.</span></label>
      <select id="final_severity" name="final_severity" defaultValue={str("final_severity")}>
        <option value="">Not needed</option>
        <option value="2">2: serious</option>
        <option value="3">3: severe</option>
      </select>
      <Err text={e.final_severity} />

      <fieldset>
        <legend>Dimension scores (0 to 3, leave empty if not applicable)</legend>
        <p className="hint">For slop, at least one must be 2 or more. For not_slop, none may be.</p>
        {DIMENSIONS.map((d) => (
          <div key={d}>
            <label htmlFor={`dim_${d}`}>{pretty(d)}</label>
            <select id={`dim_${d}`} name={`dim_${d}`} defaultValue={str(`dim_${d}`)}>
              <option value="">-</option><option>0</option><option>1</option><option>2</option><option>3</option>
            </select>
            <Err text={e[`dim_${d}`]} />
          </div>
        ))}
        <Err text={e.dims} />
      </fieldset>

      <details>
        <summary>Problem tags (required for slop and borderline, empty otherwise)</summary>
        <fieldset>
          <legend>Pick any that apply</legend>
          {Object.entries(TAGS).map(([tag, t]) => (
            <label key={tag} className="choice" title={t.definition}>
              <input type="checkbox" name="final_tags" value={tag} defaultChecked={([] as string[]).concat(v.final_tags ?? []).includes(tag)} />
              <span><strong>{pretty(tag)}</strong>{t.definition}</span>
            </label>
          ))}
        </fieldset>
      </details>
      <Err text={e.final_tags} />

      <label htmlFor="final_rationale">Rationale <span className="hint">The standard, what failed or held up, why it matters. At least 8 words.</span></label>
      <textarea id="final_rationale" name="final_rationale" defaultValue={str("final_rationale")} />
      <Err text={e.final_rationale} />

      <label htmlFor="final_evidence">Evidence: a quote copied exactly from the text <span className="hint">Optional.</span></label>
      <input id="final_evidence" name="final_evidence" type="text" defaultValue={str("final_evidence")} />
      <Err text={e.final_evidence} />

      <label htmlFor="final_fix">Suggested fix <span className="hint">Required for slop and borderline.</span></label>
      <textarea id="final_fix" name="final_fix" defaultValue={str("final_fix")} />
      <Err text={e.final_fix} />

      <button type="submit" disabled={pending}>{pending ? "Saving…" : "Record decision"}</button>
    </form>
  );
}
