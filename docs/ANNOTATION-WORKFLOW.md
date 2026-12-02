# Building the first human-reviewed dataset (Milestone 1)

This is how the project gets from a synthetic pilot to data the training notebook will accept. It costs nothing: a
spreadsheet program (LibreOffice Calc, Google Sheets, or Excel), Python, and this repository. No web app is involved.
The Community Lab (`community-lab/`) is written but not deployed; once it is, it will be a second route to the same result.

Target, from the notebook's data gate (`docs/colab-training.md` §6):

- at least 300 training records across `not_slop`, `borderline`, and `slop`, with at least 50 of each;
- at least 20 per class in validation;
- at least 80% human-reviewed labels;
- at least 50% non-synthetic records;
- validation double-annotated or adjudicated;
- at least 3 domains with 30 or more records.

With the 60/20/20 split and excluded labels, that means about **650 annotated records**, at least about 115 in the
smallest class (the arithmetic is in `docs/colab-training.md` §6). Start with a batch of 100–150 records to
measure agreement and the drop-out rate before collecting the rest. If agreement is low, fix the guide first.

## 1. Collect candidates (content without labels)
Allowed sources. Every candidate records its rights:

- **Your own writing, or writing whose authors give written permission.** Use `source.type`
  `community_submission`, license `CC-BY-4.0` (or whatever the author agrees to), and `permission_basis` saying
  who gave permission and when.
- **Openly licensed texts** (CC0, CC BY, public domain) where the license is stated on the page. Use
  `licensed_dataset` or `public_domain_text`, and give the URL.
- **Not allowed:**
  - text copied from sites without a license;
  - private messages;
  - anything containing personal data or secrets;
  - text generated and labelled by the same model (it stays a synthetic example at most).

Include good work, not only bad. The dataset needs high-quality human and AI-assisted examples too (`not_slop`), or
a model will learn "everything is slop".

Write one JSON object per line in `data/interim/candidates-<batch>.jsonl`. Example:

```json
{"id": "aislop-text-000NNN", "domain": "technical_documentation", "subdomain": "readme", "language": "en",
 "content": "…", "context": "Who it is for and what it must do.", "task_spec": "Acceptance criteria if known.",
 "origin": {"label": "unknown", "evidence": null},
 "source": {"type": "community_submission", "url": null, "title": null, "creator": null, "license": "CC-BY-4.0",
            "permission_basis": "<who gave permission, how, and on what date>", "collected_at": "<YYYY-MM-DD>"},
 "dataset": {"synthetic_example": false, "leakage_group": "author-k", "dataset_version": "0.2.0"}}
```

- The example values in angle brackets are placeholders: fill them in from the real permission record. Replace `000NNN` with the next unused number. The pilot ends at `aislop-text-000042`, and IDs are never reused.
- `leakage_group` groups records from the same author, source, or template, so they are never split across train and test.
- Set `origin` to `verified_human`, `verified_ai`, or `hybrid` only with evidence. Otherwise use `unknown`.

## 2. Make one sheet per annotator
Use at least two annotators who work **independently**. Each one has a pseudonym (`ann-` plus a few letters); real
names are never stored.

```bash
python tools/dataset/annotation_sheets.py make-sheet data/interim/candidates-b1.jsonl --annotator ann-k3 --out data/interim/sheets/b1-ann-k3.csv
python tools/dataset/annotation_sheets.py make-sheet data/interim/candidates-b1.jsonl --annotator ann-m7 --out data/interim/sheets/b1-ann-m7.csv
```

Give each annotator only their own sheet, plus `data/ANNOTATION_GUIDE.md` and `TAXONOMY.md`.

## 3. Annotate in a spreadsheet
| Column | What to enter |
|---|---|
| `overall` | `not_slop`, `borderline`, `slop`, `insufficient_context`, or `out_of_scope`. Leave empty to skip a row |
| `severity` | 0 for not_slop, 1 for borderline, 2 or 3 for slop; empty for the last two labels |
| `issue_tags` | Tags from `TAXONOMY.md`, separated by `;`. Empty for not_slop |
| `dimensions` | Such as `specificity=3; task_fulfilment=2`. Slop needs at least one dimension scored 2 or more |
| `rationale` | The standard, what failed, why it matters, and the evidence (at least 8 words) |
| `evidence_quotes` | Exact text copied from `content`, separated by `||` |
| `suggested_fix` | Required for slop and borderline |
| `confidence` | `low`, `medium`, or `high` |
| `notes` | Optional |

Save as CSV, keeping UTF-8.

## 4. Merge and adjudicate
```bash
python tools/dataset/annotation_sheets.py merge data/interim/candidates-b1.jsonl data/interim/sheets/b1-ann-k3.csv data/interim/sheets/b1-ann-m7.csv --out data/interim/b1-merged.jsonl --pending data/interim/b1-pending.jsonl --report data/interim/b1-agreement.json
```

- Rows where both annotators agree on the label, severity, and tags are written with `label_source = human_double`.
- Any disagreement goes to `b1-pending.jsonl`, never to the merged file.
- For pending items, a third person fills an adjudication sheet. Make it with `make-sheet --annotator ann-adj`, then
  re-run the merge with `--adjudication <that sheet>`. Adjudicated records keep both original labels in
  `annotation.individual_labels`.
- Bad rows (quotes not found in the content, unknown tags, wrong severity) stop the merge with a message naming the
  row. Every merged record passes `validate_dataset.py`.
- `b1-agreement.json` reports percent agreement, Krippendorff's alpha, and (for two annotators) Cohen's kappa on the
  overall label. Publish these numbers with the release. A low alpha means the guide or the label definitions need
  work before more data is collected.
- The same report has two quality-control signals. They never change the merge.
  - `identical_rationale_items`: records where two annotators wrote the same rationale. Ask whether they worked
    independently; if not, re-annotate those records.
  - `label_counts_by_annotator`: one annotator labelling nearly everything the same way suggests careless work.
    Review it with that annotator, not by discarding their labels.
- Disagreement is preserved, not averaged: pending records keep every individual label, and adjudicated records keep
  them too. Annotators are never scored by how often they agree with the majority.

## 5. Build the release
1. Append the merged records to a new file, `data/processed/aislop-text-v0.2.jsonl`. Never change the published
   `v0.1` file.
2. Run `deduplicate.py --write`, then `build_splits.py`, then `validate_dataset.py --splits-dir`, then
   `report_dataset.py`.
3. Update `data/DATASET_CARD.md` with the counts, agreement, and limitations.
4. Run the notebook. Train only if the gate passes.

## What this workflow does not do
- It does not find annotators or content. That is the real Milestone 1 work.
- It does not check facts or licenses for you. The annotator and maintainer remain responsible.
- It records disagreement but does not resolve it. Resolution is the adjudicator's decision.
