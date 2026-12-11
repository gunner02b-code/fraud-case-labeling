# Fraud case labeling and partner memos

A fraud analyst's daily work is reviewing flagged cases, deciding what each one really is, and
explaining the call to people who aren't fraud experts. This project does that for 50 flagged
applications from my
[synthetic identity project](https://github.com/gunner02b-code/synthetic-identity-fraud-detection), using a written labeling guide, and then checks the labels.

**The headline:** I wrote a 9-step labeling guide, applied it to a 50-case review queue (and then
to all 699 flagged applications), wrote three memos for a partner lender, and turned what I saw
while labeling into six concrete fixes for the product and data science teams.

**Skills shown:** case review and labeling, written decision rules, label QA, partner memos,
turning casework into product and data science feedback, SQL and Python.

## What's in here

| File | What it is |
|---|---|
| `LABELING_GUIDE.md` | The decision steps, labels, confidence levels and actions, with the reasoning behind them |
| `pull_cases.py` | Builds the review queue: 50 flagged cases, 10 from each kind of alert, with all the evidence on one row |
| `label_cases.py` | Applies the guide to every case, writes a plain-English reason for each, and checks the results |
| `output/case_queue.csv` | The 50 cases and their evidence (blank labels, for practice) |
| `output/labeled_cases.csv` | My label, confidence, action and reason for each case |
| `output/qa_report.md` | How the labels compare with the truth, on the 50 and on all 699 flagged |
| `memos/` | Three partner memos: identity theft confirmed, a family cleared, a contact mismatch cleared |
| `FEEDBACK_FOR_PRODUCT.md` | Six gaps in the detection logic that labeling exposed, each with a proposed fix |

## How to run it

Needs Python 3 and the [synthetic identity project](https://github.com/gunner02b-code/synthetic-identity-fraud-detection)
cloned next to this one. It builds that project's database automatically if it isn't there.

```bash
git clone https://github.com/gunner02b-code/synthetic-identity-fraud-detection.git
git clone https://github.com/gunner02b-code/fraud-case-labeling.git
cd fraud-case-labeling
python3 pull_cases.py     # makes output/case_queue.csv
python3 label_cases.py    # makes output/labeled_cases.csv and output/qa_report.md
```

## Results

- **The 50-case queue:** 28 synthetic identity, 3 identity theft, 19 not fraud. All 50 matched the
  answer key, including 10 cases from the new ring that nobody had confirmed yet.
- **All 699 flagged applications:** 599 decided with 1 mistake; 100 sent for more information
  (11 of those were really identity theft).
- **Fraud found that wasn't confirmed before:** 11 of the 50 cases.

These numbers are high because the data is fake and I designed it, so it's far cleaner than real
casework. What carries over to a real job is the method: written rules, a reason for every label,
a confidence level, an honest "needs more info" pile, and a check of the labels afterwards.

## Try it yourself

Open `output/case_queue.csv` in Excel or Google Sheets, hide the `already_confirmed_fraud` column,
and label a few cases yourself using the guide. Then compare with `output/labeled_cases.csv`.

## A note on data

All cases come from the fake data in the synthetic identity project. Memos refer to case IDs and never show full SSNs
or dates of birth, the same as you'd do with real customer data.
