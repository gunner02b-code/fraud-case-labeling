# Fraud case labeling guide

How I decide what a flagged application really is. Work top to bottom; the first rule that fits
wins. Every label gets a **confidence** (High, Medium, Low), an **action**, and a one- or
two-sentence **reason** someone else could check.

`label_cases.py` follows this guide exactly, so the labels can be reproduced at volume.

## Labels

| Label | Means |
|---|---|
| `synthetic_identity` | A made-up person, usually a real-looking SSN with an invented name and birthday |
| `identity_theft` | A real person's identity used by someone else |
| `not_fraud` | A real person applying for themselves (households, young adults, people new to credit) |
| `needs_more_info` | Evidence points both ways; get documents or a second reviewer before deciding |

## Decision steps

| # | If you see this | Label | Confidence | Action |
|---|---|---|---|---|
| 1 | Linked to a cluster of 10+ apps where at least half are confirmed fraud | synthetic_identity | High | Decline or close; add to the ring case |
| 2 | The same SSN used earlier with a different name or date of birth | synthetic_identity | High | Decline or close |
| 3 | Linked to a cluster of 10+ apps with mostly different last names, none confirmed yet | synthetic_identity | Medium | Escalate as a possible new ring; hold funding |
| 4 | 10+ year credit file, contact details not on the bureau file, **but** paying on time for 3+ months | not_fraud | Medium | Clear |
| 5 | 10+ year credit file, contact details not on the bureau file, plus a brand-new email or out-of-state IP | identity_theft | High if no payment was ever made, else Medium | Close; contact the real person at the phone on their credit file |
| 6 | Several people at one address, all with the same last name, with 5+ years of credit | not_fraud (household) | High | Clear; consider a household exception to the address rule |
| 7 | Age 22 or under, authorized-user lines, no links to strangers | not_fraud (young adult on a parent's card) | Medium | Approve with a starter limit |
| 8 | Age 25+, credit file under 2 years, no piggybacking, no links | not_fraud (new to credit) | Low | Verify ID documents and income first |
| 9 | Anything else | needs_more_info | Low | Request documents; second review |

## Why these steps, in this order

- **Links come first.** A person can't control who else uses their phone, device or address, so
  links to confirmed fraud are the strongest evidence there is.
- **One SSN, two people** is close to impossible for honest applicants.
- **Payment behavior can clear a case.** Identity thieves almost never pay. Synthetic identities
  pay on purpose for a few months before they bust out, so on-time payment clears identity theft
  suspicion but **not** synthetic suspicion.
- **The honest look-alikes** (households, young adults on a parent's card, adults new to credit)
  trip the same rules as fraud. Each gets an explicit step so they aren't declined by default.

## Writing the reason

- Say what you saw, with the numbers: "28-year credit history, email 10 days old", not "suspicious".
- Name the one or two facts that decided it.
- Never paste full SSNs, account numbers or dates of birth into notes or memos. Use the case ID.
