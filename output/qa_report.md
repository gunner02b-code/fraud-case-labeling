# QA report: labels vs. the answer key

The answer key is the truth from project 1. Real teams check labels with a second reviewer and with later outcomes instead.

- Cases labeled: **50**
- Decided (not sent for more info): **50**
- Correct among decided: **50 of 50 (100%)**
- Fraud found that had not been confirmed before: **11** cases

## Accuracy by confidence

| Confidence | Cases | Correct |
|---|---|---|
| High | 23 | 23 (100%) |
| Medium | 18 | 18 (100%) |
| Low | 9 | 9 (100%) |

## My label (rows) vs. the truth (columns)

| | synthetic_identity | identity_theft | not_fraud |
|---|---|---|---|
| synthetic_identity | 28 | 0 | 0 |
| identity_theft | 0 | 3 | 0 |
| not_fraud | 0 | 0 | 19 |
| needs_more_info | 0 | 0 | 0 |

## Cases the guide got wrong

None.

## Cases sent for more info

None.

## The same guide on all flagged applications

- Flagged applications (score 25+): **699**
- Decided: **599**, correct: **598 (99.8%)**
- Sent for more info: **100** (11 of them were really fraud)

This is fake data that I designed, so it is far cleaner than real casework. The point is the method: written rules, a reason for every label, a confidence level, and a check of the labels afterwards. On real data, expect the "needs more info" pile and the error rate to be much bigger.
