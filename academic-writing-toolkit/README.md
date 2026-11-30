# academic-writing-toolkit

Skills:
- **academic-voice**: writes and edits academic prose that has a real argument, a visible stance and honest evidence.
- **no-ai-fingerprints**: drafts, edits or audits text so it has none of the observable AI-writing fingerprints (vocabulary, stock phrases, structure, citations, technical claims, chatbot leftovers). Includes `scripts/scan_fingerprints.py` and five test cases in `evals/`.

The two skills are built to work together. Neither one fabricates sources or plants deliberate errors, and neither claims to guarantee any AI-detector result.

Install in Claude Code: `claude plugin install ./academic-writing-toolkit` (or add it through a marketplace). Run the tests with `claude plugin eval`.
