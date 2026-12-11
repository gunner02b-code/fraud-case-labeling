# What labeling taught me: notes for the product and data science teams

Labeling cases one at a time shows where the detection logic is weak. These are the gaps I found
labeling 50 cases from the review queue, each with a proposed fix.

| # | What I kept seeing | Why it matters | Suggested fix |
|---|---|---|---|
| 1 | Young adults (18 to 22) on a parent's card trip the piggyback rule | About half of all young applicants get flagged; these are future long-term customers | Don't fire the piggyback rule under age 23 unless the applicant is also linked to strangers |
| 2 | Families sharing a phone or address trip the link rules | Households were most of the honest people flagged at a score of 50 | Add a "same last name at the address" feature that lowers the score |
| 3 | The newest ring used aged emails and no authorized-user lines | The two rules built for synthetic identities caught none of its 36 applications | Weight link features above profile features; fraudsters change profiles faster than devices and phones |
| 4 | "Phone and address match the bureau" was true for most synthetic applicants | Fraudsters build the bureau file themselves, so a match proves nothing for synthetics | Use bureau match only as an identity theft signal, never to clear a synthetic suspicion |
| 5 | Paying on time cleared identity theft cases quickly | Thieves rarely pay; synthetic fraudsters pay on purpose for a few months | Add months paid and card utilization to the review screen, with the caveat in #4 |
| 6 | 11 identity theft cases landed in "needs more info" across the full queue | All 11 had a long credit file and contact details not on the bureau file, but an older email and an in-state IP, so nothing else tipped them | Re-review automatically after a missed first payment, and add a device history feature (has this person ever used this device before?) to decide them at application |
