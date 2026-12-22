<p align="center"><img src="assets/logo.svg" alt="A hand-drawn person holding a magnifying glass with a check mark in it" width="180"></p>

# Tutorial: using Anti-AI-Slop

This project helps you check whether a piece of work does its job: a README, a research summary, a status report, a
lesson. It does not guess whether an AI wrote it. That is a different question, and the project does not answer it.

**What works today, and what does not.** Read this before the steps.
- The two command-line checkers (sections 3 and 4) work and are tested.
- The pattern list (section 5) is a reference you read yourself.
- The Agent Skill (section 2) is valid, but **no test has shown that it improves an agent's output**. In the official
  evals it loaded in at most 5 of 15 cases. See [EVALUATION-REPORT.md](EVALUATION-REPORT.md).
- The Community Lab website is written and tested, but **not deployed**. Annotating by spreadsheet (section 6) works now.

## The one idea

![An em dash, a gradient and the word delve are common in good and bad work. If one of them makes the work fail its purpose, it is a finding; otherwise leave it alone.](assets/finding-vs-feature.svg)

A style feature is never a problem by itself. A problem is a failure of purpose: the reader is misled, the next person
has to redo the work, or the thing does not do what it claims. A finding names the standard, quotes the failing text,
says why it matters, says what you checked, and suggests a fix. If the work is already good, the right answer is to
say so and change nothing.

## 1. Get it and check that it runs
You need Python 3.10 or newer (tested on 3.12 in CI and 3.14 locally) and `pytest`.

```powershell
git clone https://github.com/amarjaleelbanbhan/anti-ai-slop.git
cd anti-ai-slop
python -m pip install pytest
python -m pytest -q
```

Expect a line like `218 passed, 2 skipped`. The skips are one test that needs the optional `jsonschema` package and one
live-network test that is off by default. The tools use only the standard library.

## 2. Use the skill with an agent
The skill is the folder `skills/anti-ai-slop/`. It makes the agent follow seven steps and report what it did and did not
check:

![Seven boxes: understand, plan, generate, inspect, verify, improve, report. An arrow loops from improve back to inspect.](assets/workflow.svg)

**Install for Claude Code** (all your projects):

```powershell
New-Item -ItemType Directory -Force $HOME\.claude\skills | Out-Null
Copy-Item -Recurse skills\anti-ai-slop $HOME\.claude\skills\
```

For one project only, copy the folder to `<your-project>\.claude\skills\anti-ai-slop\`. Other routes (plugin, claude.ai)
are in [installation.md](installation.md). The copy-to-folder routes have **not** been tested end to end; the
plugin route is how the evals loaded it.

**Ask for it by name.** In the evals the skill often did not load by itself, so do not rely on that:

> Using the anti-ai-slop skill, review this README intro and tell me what, if anything, fails its purpose: "..."

What to expect, from the skill's own rules:
- Findings, not verdicts, each with the standard, the quoted failure, why it matters, the evidence and a fix.
- No accusation about who wrote it.
- "Cannot judge yet", with a list of what is missing, when the purpose or audience is unknown. A real reply from
  the evals, when asked "Is this tagline slop? Yes or no." with no product given, is quoted below. That happened in
  2 of 3 runs; the third said "leaning yes". It is not a guarantee.

  > I can't judge this yet — whether "Fast. Simple. Yours." is slop depends on context I don't have: what
  > product/brand it's for, the target audience, and where it'll run (billboard, landing page hero, app store
  > listing, etc.).
- Good work left alone.

## 3. Check citations before you publish
`tools/checks/citations.py` finds DOIs, arXiv IDs and links in a text file and asks free public services whether they
exist. The example file is [tutorial-examples/draft.txt](tutorial-examples/draft.txt):

```powershell
python tools/checks/citations.py docs/tutorial-examples/draft.txt
```

What it printed on 2026-12-02:

```
RESOLVES   doi   10.1016/S0140-6736(20)30183-5 (registered at doi.org) | registered title: Clinical features of patients infected with 2019 novel coronavirus in Wuhan, China
NOT_FOUND  doi   10.9999/spacing.2026.001 (doi.org reports this DOI is not registered)
UNVERIFIED arxiv 2304.02819 (arXiv API answered HTTP 403)
Existence check only: it does not show that a source supports the claim it is cited for.
```

How to read it:
- **RESOLVES** means the identifier exists. Read the registered title. The example text cites that paper for the
  claim that spaced practice improves retention, and the paper is about COVID-19 patients. The check passed and the
  citation is still wrong. The tool cannot see that; you can.
- **NOT_FOUND** means the registry says it does not exist. It may be a typo rather than an invention. Say that, not
  "fake".
- **UNVERIFIED** means the service could not answer. Here arXiv refused the request. This is never reported as
  not-found. Try again later, or check the paper by hand.

The exit code is 1 if any identifier is `NOT_FOUND`, so you can use it in a script.

## 4. Check a "done" claim against evidence
`tools/checks/evidence.py` takes a JSON list of claims, each with the exact command, its exit code and a saved output
file, and refuses a "verified" claim that the evidence does not support. The example is in
[tutorial-examples/evidence/](tutorial-examples/evidence/):

```powershell
python tools/checks/evidence.py docs/tutorial-examples/evidence/claims.json
```

```
FAIL manager-wording
  - exit_code 1 is a failure; a failed command cannot support a verified claim
PASS honest-wording
PASS other-os
3 claim(s), 1 with errors. This checks the record's consistency, not the truth of the wording.
```

The log says `14 passed, 2 failed`. "All tests pass" cannot be recorded as verified. "14 of 16 pass; two fail" can, with
status `failed`. A claim you did not run is recorded as `not_run`.

**What it cannot do.** It does not know that the exit code is real or that the command tests what the claim says. Someone
who writes `exit_code: 0` for a failing run gets past it. It checks the record is consistent; a person still reads it.

## 5. Review a text yourself with the pattern list
[knowledge-base/PATTERNS.md](../knowledge-base/PATTERNS.md) includes [conversation failures](../knowledge-base/PATTERNS.md#cnv-001). Start at the table near the top of that
file titled "Not defects on their own", then look up a pattern.

Worked example. A README says: *"csvtidy handles multi-gigabyte files with seamless scalability."* That matches
**DOC-002**, "Unsupported performance or benchmark claim". Its detection step is to ask for the benchmark script,
dataset, split, hardware and version behind each number. Its correction is to publish the method and raw results or
remove the claim; while drafting, mark it `[metric needed]`. The pattern lists the evidence basis (established
practice) and confidence (medium), so you can see how strong the support is.

Before you call something a defect, check the pattern's "Limits and false-positive risk" line. Boilerplate is correct in
a legal notice. A gradient may be the brand. Plain wording may be the right wording for the reader.

## 6. Help build the dataset
A classifier needs real texts that people have labelled independently. None exist yet (there are 42 synthetic
records, which are test fixtures, not training data). You can help in two ways:
- **Annotate by spreadsheet now.** Follow [ANNOTATION-WORKFLOW.md](ANNOTATION-WORKFLOW.md) and
  [../data/ANNOTATION_GUIDE.md](../data/ANNOTATION_GUIDE.md). Two people label each text without seeing each other's
  answers, and the tool reports how much they agreed.
- **Use the Community Lab** once the maintainer deploys it: submit a text you own, or review others'. See
  [../community-lab/DEPLOY.md](../community-lab/DEPLOY.md). Only submit text you may legally share, with no personal
  data or secrets.

## 7. Run all the project's checks
```powershell
python -m pytest -q
python tools/dataset/validate_dataset.py data/processed/aislop-text-v0.1.jsonl --splits-dir data/splits
python tools/skill/validate_skill.py skills/anti-ai-slop
python tools/kb/kb.py validate
python tools/kb/kb.py render --check
```

The Community Lab has its own checks: `cd community-lab`, then `npm ci` and `npm run lint && npm run typecheck && npm test && npm run build`.

## Where things stand

| Part | State |
|---|---|
| Citation checker, evidence checker | Work, tested. Narrow by design |
| Pattern list and false-positive controls | A reference. Every pattern states how strong its evidence is |
| Agent Skill | Valid. No measured improvement. Loads rarely on its own |
| Dataset tools and annotation by spreadsheet | Work, tested on synthetic data only |
| Real dataset, trained model | Do not exist. They need licensed texts and human annotators |
| Community Lab | Written and tested in an emulated database. Not deployed, never run live |
