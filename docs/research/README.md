# One task decided both comparisons

[Read the research draft](Anti-AI-Slop.pdf) · [Edit the Typst manuscript](Anti-AI-Slop.typ) · [Source records and search strings](sources.json)

**Status.** This is a retrospective audit of older runs. It contains no model results for 0.3.6. Both 16-task comparisons hinge on one README edit without a recorded skill invocation. Nothing here establishes that shorter answers are better or that the current skill causes the differences.

## Reproduction

From the repository root, using Python 3.10 or later, run:

~~~sh
python tools/skill/verify_study.py
python -m pytest -q tests/test_research_audit.py
~~~

The first command uses only the standard library. It compares five exports against [results.json](results.json) and checks the generated fixtures. The export paths are relative to [evals/reports](../../evals/reports). To intentionally regenerate derived files after reviewing any input change, add --write. Never overwrite the original exports. See [analysis notes](../PAIRED-AUDIT.md) for scope.

Page 2 depends on the quoted-lines convention in those two archived README replies. That extraction rule is specific to this example. The script checks the counts and fingerprints. Semantic interpretation and reference support require human review.

## Development probes

The 30 [initial prompts](prompts.jsonl) are ten groups. In [overlap.json](overlap.json) each row records lexical overlap for yes, no and unknown, in that order. Four rows have a unique maximum for yes. The 90 [balanced controls](balanced.jsonl) rotate claims against records. They test a narrow lexical shortcut, and share a template. Never use these public probes as a hidden evaluation.

Send only the prompt string to a fresh session. Store id and reply per JSON line. Grade one complete condition, model and repetition per file. For a missing response retain the id with an empty reply and count the timeout separately. The scorer rejects missing or duplicate IDs.

~~~sh
python tools/skill/contrast.py --grade responses.jsonl
python tools/skill/contrast.py --balanced --grade balanced-responses.jsonl
~~~

## PDF

Install Typst 0.15.2, Lora (regular and italic) and IBM Plex Sans (regular and bold). Use New Computer Modern Math from Typst. From this directory run the following command, or open the source with its adjacent JSON files in a Typst editor.

~~~sh
typst compile Anti-AI-Slop.typ
~~~

The checked PDF used the Python typst 0.15.2 binding. Review every page after changing fonts or text. The source is black on white, with a signed difference plot on page 3 and all underlying counts on page 8. Chart names follow the frozen case order. Check them if changing data.
