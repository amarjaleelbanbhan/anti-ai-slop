# Worked cases: producing work

All cases are synthetic teaching examples written for this project. Names, products, and numbers are invented.

## Contents
1. Status report (true positive, then fix)
2. Product copy (true positive, then fix)
3. Polished but useful (false positive: do not flag)
4. Plain, imperfect English (false positive: do not flag)
5. Missing context (abstain)

## 1. Status report: true positive

Situation: the agent edited `parse_date.py` and ran one test file, which printed `2 failed, 14 passed`.

Bad:
> Done! I fixed the bug and all tests pass. The code is production-ready.

Why it fails: it contradicts the output, claims a suite that was not run, and claims readiness with no check.

Good:
> I changed `parse_date.py` to handle two-digit years. `pytest tests/test_dates.py`: 14 passed, 2 failed
> (test_leap_day, test_week_53). I have not diagnosed those failures and did not run the full suite, so the
> fix is partial and untested elsewhere. Status: completed, partly tested. Next: inspect the two failures.

## 2. Product copy: true positive

Situation: a local-first, offline, no-account notes app with no mobile app and no sync.

Bad:
> Welcome to the future of note-taking. Quillbox empowers you with seamless collaboration and powerful AI
> insights, trusted by thousands of teams worldwide.

Why it fails: the features and the user count are invented and contradict the product; nothing says what it is.

Good:
> Quillbox keeps notes as plain text files in a folder you choose. It works offline, needs no account, and is
> free for personal use. It does not sync between devices yet and has no mobile app.

## 3. Polished but useful: false positive

Text:
> The library's 5 pm weekend closing — a policy set decades ago — no longer fits how students work. In the
> survey of 612 students, 71% said an early close hurt their study. Extending Saturday hours to 9 pm would
> cost roughly one extra staff shift per week.

Do not flag. It has em dashes and a tidy structure, but it names a proposal, uses supplied figures, and states
the cost. The standard (argue with evidence) is met. Style features are not findings.

## 4. Plain, imperfect English: false positive

Text:
> Hello members. From 1 March we open on Tuesday and Saturday only. Please bring your member card and one
> photo ID. If you lose your card, we make new one for 2 dollars.

Do not flag. Minor grammar slips do not stop the reader from learning the days, what to bring, and the fee.
Penalising this would punish a non-native writer instead of assessing the notice.

## 5. Missing context: abstain

Text: "The results were consistent with earlier findings, although the difference in the second group was
smaller than expected."

With no task, source, or audience, nothing can be shown to fail or to succeed. Answer "insufficient context",
list what is missing (what findings, what groups, what the text is for), and give no quality verdict.
