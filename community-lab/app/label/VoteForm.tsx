"use client";

import { useActionState } from "react";
import { castVote, type VoteState } from "@/app/actions/cases";
import { TAGS } from "@/lib/taxonomy";

const VERDICTS = [
  { value: "not_slop", title: "It does its job", text: "It meets the standard of its purpose. A good text is a valid answer." },
  { value: "borderline", title: "Partly", text: "Some real problems, but it is still usable." },
  { value: "slop", title: "It fails its purpose", text: "It looks finished but does not hold up when checked. Say what failed." },
  { value: "insufficient_context", title: "I can't judge this", text: "The purpose or context is too thin to decide. This is never a wrong answer." },
  { value: "out_of_scope", title: "Not the kind of text this project covers", text: "For example code, or a poem judged as a poem." },
];

function Err({ text }: { text?: string }) {
  return text ? <p className="error" role="alert">{text}</p> : null;
}

export function VoteForm({ submissionId, content }: { submissionId: string; content: string }) {
  const [state, action, pending] = useActionState<VoteState, FormData>(castVote, undefined);
  if (state?.saved) {
    return (
      <div className="ok" role="status">
        <strong>Case closed. Your vote is recorded.</strong>
        <p>Now that you have voted, here is where other reviewers stand so far:</p>
        <ul>
          {state.counts.map((c) => <li key={c.overall}>{c.overall.replaceAll("_", " ")}: {c.votes}</li>)}
        </ul>
        <p className="muted">Nothing is awarded for matching the majority. Staff decide what enters the dataset.</p>
        <a className="button" href="/label">Next case</a>
      </div>
    );
  }
  const errors = state?.errors ?? {};
  const v = state?.values ?? {};
  return (
    <form action={action} noValidate>
      <input type="hidden" name="submission_id" value={submissionId} />
      {state?.formError ? <p className="error" role="alert">{state.formError}</p> : null}

      <fieldset>
        <legend>Your verdict</legend>
        {VERDICTS.map((x) => (
          <label key={x.value} className="choice">
            <input type="radio" name="overall" value={x.value} defaultChecked={v.overall === x.value} required />
            <span><strong>{x.title}</strong>{x.text}</span>
          </label>
        ))}
        <Err text={errors.overall} />
      </fieldset>

      <label htmlFor="severity">How serious? <span className="hint">Only for &quot;fails its purpose&quot;: 2 serious, 3 severe. Other verdicts set it for you.</span></label>
      <select id="severity" name="severity" defaultValue={String(v.severity ?? "")}>
        <option value="">Not needed</option>
        <option value="2">2: serious</option>
        <option value="3">3: severe</option>
      </select>
      <Err text={errors.severity} />

      <label htmlFor="rationale">Why? <span className="hint">The standard it had to meet, what failed (or held up), why it matters. At least 8 words.</span></label>
      <textarea id="rationale" name="rationale" defaultValue={String(v.rationale ?? "")} required />
      <Err text={errors.rationale} />

      <label htmlFor="evidence_quote">Evidence: a quote copied exactly from the text <span className="hint">Optional, but quoted evidence counts toward your Evidence hunter badge and strengthens the case.</span></label>
      <input id="evidence_quote" name="evidence_quote" type="text" defaultValue={String(v.evidence_quote ?? "")} />
      <Err text={errors.evidence_quote} />

      <details>
        <summary>Problem tags (required for &quot;partly&quot; and &quot;fails its purpose&quot;, otherwise leave empty)</summary>
        <fieldset>
          <legend>Pick any that apply</legend>
          {Object.entries(TAGS).map(([tag, t]) => (
            <label key={tag} className="choice" title={t.definition}>
              <input type="checkbox" name="issue_tags" value={tag} defaultChecked={([] as string[]).concat(v.issue_tags ?? []).includes(tag)} />
              <span><strong>{tag.replaceAll("_", " ")}</strong>{t.definition}</span>
            </label>
          ))}
        </fieldset>
      </details>
      <Err text={errors.issue_tags} />

      <label htmlFor="suggested_fix">How would you fix it? <span className="hint">Needed for &quot;partly&quot; and &quot;fails its purpose&quot;.</span></label>
      <textarea id="suggested_fix" name="suggested_fix" defaultValue={String(v.suggested_fix ?? "")} />
      <Err text={errors.suggested_fix} />

      <label htmlFor="confidence">How sure are you?</label>
      <select id="confidence" name="confidence" defaultValue={String(v.confidence ?? "")} required>
        <option value="" disabled>Choose one</option>
        <option value="low">Not very</option>
        <option value="medium">Fairly</option>
        <option value="high">Very</option>
      </select>
      <Err text={errors.confidence} />

      <details>
        <summary>The text, again</summary>
        <blockquote className="case">{content}</blockquote>
      </details>
      <button type="submit" disabled={pending}>{pending ? "Recording…" : "Close this case"}</button>
    </form>
  );
}
