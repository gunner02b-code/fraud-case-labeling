# Partner memo: CASE-037, flagged for a shared phone, cleared as a household

**To:** Credit operations, partner lender
**Decision:** Not fraud (High confidence). Approve as normal.

## Why it was flagged

The shared phone rule fired: two other people with different SSNs had used this phone number
in the previous 6 months, and five people have used it this year. That pattern usually means a fraud ring.

## Why it's a family

| Applied | Age | Credit history | Email age |
|---|---|---|---|
| Jan 8 | 31 | 9 years | 10 years |
| Sep 6 | 38 | 7 years | 2 years |
| Sep 30 | 70 | 44 years | 13 years |
| Oct 10 (this case) | 76 | 30 years | 9 months |
| Oct 17 | 76 | 53 years | 16 years |

All five share **one last name, one apartment and one home phone**, and each uses their own
device. Their credit histories run from 7 to 53 years, which synthetic identities never have.
The applicant's own phone and address match the credit bureau, and they made their first payment
on time.

## Recommendation

Approve. Ask the rules team for a household exception: when everyone sharing a phone or address
has the same last name and 5+ years of credit history, lower the score instead of alerting.
In this dataset, households were most of the honest people flagged at a score of 50.
