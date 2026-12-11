"""
Step 2: label every case in the queue using the decision rules in
LABELING_GUIDE.md, and write a plain-English reason for each label.

Then check the labels against the answer key from project 1 (the truth you
never get in real life) to see where the guide works and where it fails.

Outputs:
  output/labeled_cases.csv   label, confidence, action and reason per case
  output/qa_report.md        accuracy, mistakes, and what they teach
"""
import csv
import os
import sys
import sqlite3
from collections import Counter

HERE = os.path.dirname(os.path.abspath(__file__))


def _find_project_1():
    """Project 1 lives in a sibling folder. Set FRAUD_P1_DIR to point elsewhere."""
    candidates = [os.environ.get("FRAUD_P1_DIR", ""),
                  os.path.join(HERE, "..", "synthetic-identity-fraud-detection"),
                  os.path.join(HERE, "..", "project-1-synthetic-identity")]
    for c in candidates:
        if c and os.path.exists(os.path.join(c, "generate_data.py")):
            return c
    sys.exit("Can't find project 1. Clone synthetic-identity-fraud-detection next to this "
             "folder, or set FRAUD_P1_DIR to its path.")


QUEUE = os.path.join(HERE, "output", "case_queue.csv")
ALL_FLAGGED = os.path.join(HERE, "output", "all_flagged.csv")
LABELED = os.path.join(HERE, "output", "labeled_cases.csv")
QA = os.path.join(HERE, "output", "qa_report.md")
P1_DB = os.path.join(_find_project_1(), "fraud.db")


def num(r, k):
    v = r[k]
    return int(v) if v not in ("", None) else 0


def label_case(r):
    """The decision guide, top to bottom. First match wins.
    Returns (label, confidence, action, reason)."""
    n = lambda k: num(r, k)
    apps, confirmed, last_names = n("cluster_apps"), n("cluster_confirmed"), n("cluster_last_names")

    # 1. Part of a ring we already confirmed
    if apps >= 10 and confirmed / apps >= 0.5:
        return ("synthetic_identity", "High", "Decline or close; add to the ring case",
                f"Linked to cluster {r['cluster_id']}, where {confirmed} of {apps} applications are "
                f"already confirmed synthetic identity fraud.")

    # 2. One SSN, more than one person
    if n("r1_ssn_multi_identity"):
        return ("synthetic_identity", "High", "Decline or close",
                "This SSN was used earlier under a different name or date of birth. "
                "One SSN cannot belong to two people.")

    # 3. A big cluster of strangers with no labels yet: a possible new ring
    if apps >= 10 and last_names / apps >= 0.5:
        return ("synthetic_identity", "Medium", "Escalate as a possible new ring; hold funding",
                f"Linked to cluster {r['cluster_id']}: {apps} applications under {last_names} different "
                f"last names share phones, devices or addresses. Credit file is {n('credit_file_age_months')} "
                f"months old for a {n('applicant_age')}-year-old asking for ${n('requested_amount'):,}.")

    long_file = n("credit_file_age_months") >= 120
    contact_off = n("r8_contact_not_on_file") or (not n("phone_matches_bureau") and n("r4_new_email"))

    # 4. Paying on time argues against identity theft
    if long_file and contact_off and n("months_paid") >= 3 and r["status"] in ("current", "paid_off"):
        return ("not_fraud", "Medium", "Clear; no action",
                f"Contact details don't match the credit bureau, but the account has paid on time for "
                f"{n('months_paid')} months. A thief using someone else's identity almost never pays. "
                f"Most likely the person moved or changed numbers.")

    # 5. Real person's long credit history, but contact details that aren't theirs
    if long_file and contact_off and (n("r4_new_email") or n("r7_ip_state_mismatch")):
        bad_start = n("first_payment_default") or (n("months_paid") == 0 and r["status"] != "current")
        signals = []
        if n("r4_new_email"):
            signals.append(f"an email only {n('email_age_days')} days old")
        if n("r7_ip_state_mismatch"):
            signals.append(f"applied from {r['ip_state']} with an address in {r['state']}")
        if bad_start:
            signals.append("never made a payment")
        return ("identity_theft", "High" if bad_start else "Medium",
                "Close; contact the real person at the phone on their credit file",
                f"A {n('credit_file_age_months') // 12}-year credit history with neither phone nor address "
                f"matching the bureau, plus " + ", ".join(signals) + ".")

    # 6. A family: shared address, one last name, established credit
    if n("ssns_at_address") >= 2 and n("last_names_at_address") == 1 and n("credit_file_age_months") >= 60:
        return ("not_fraud", "High", "Clear; consider a household rule exception",
                f"{n('ssns_at_address')} people share this address and all have the same last name, "
                f"with established credit ({n('credit_file_age_months') // 12} years). Looks like a household.")

    # 7. Young adult on a parent's card
    if n("applicant_age") <= 22 and n("au_tradelines") >= 1 and apps <= 3:
        return ("not_fraud", "Medium", "Approve with a starter limit",
                f"{n('applicant_age')} years old with {n('au_tradelines')} authorized-user lines and no links "
                f"to other applicants. Typical of a young person added to a parent's card.")

    # 8. Adult who is new to credit, with nothing else suspicious
    if (n("applicant_age") >= 25 and n("credit_file_age_months") < 24 and n("au_tradelines") <= 1
            and apps <= 3 and not n("r5_shared_phone_or_device") and not n("r6_shared_address")):
        return ("not_fraud", "Low", "Verify ID documents and income before approving",
                f"Thin credit file ({n('credit_file_age_months')} months) at age {n('applicant_age')}, but no "
                f"piggybacking and no links to others. Could be new to the country or to credit.")

    return ("needs_more_info", "Low", "Request ID documents; review manually",
            "Signals point both ways and none of the guide's patterns fit cleanly.")


def main():
    with open(QUEUE, newline="") as f:
        queue = list(csv.DictReader(f))
    out = []
    for r in queue:
        lab, conf, action, reason = label_case(r)
        out.append({"case_id": r["case_id"], "app_id": r["app_id"], "queue_reason": r["queue_reason"],
                    "risk_score": r["risk_score"], "label": lab, "confidence": conf,
                    "action": action, "reason": reason,
                    "already_confirmed_fraud": r["already_confirmed_fraud"]})
    with open(LABELED, "w", newline="") as f:
        w = csv.DictWriter(f, list(out[0]))
        w.writeheader()
        w.writerows(out)
    print(f"Labeled {len(out)} cases -> {LABELED}")
    print(Counter(o["label"] for o in out))
    qa(out)


def qa(out):
    """Check against the truth. Real teams do this with a second reviewer instead."""
    conn = sqlite3.connect(P1_DB)
    truth = {str(a): t for a, t in conn.execute("SELECT app_id, true_type FROM answer_key")}
    family = lambda t: ("synthetic_identity" if t == "synthetic_ring" else
                        "identity_theft" if t == "identity_theft" else "not_fraud")
    rows = []
    for o in out:
        o["truth"] = family(truth[o["app_id"]])
        o["truth_detail"] = truth[o["app_id"]]
        rows.append(o)

    decided = [o for o in rows if o["label"] != "needs_more_info"]
    right = [o for o in decided if o["label"] == o["truth"]]
    newly_found = [o for o in rows if o["label"] != "not_fraud" and o["truth"] != "not_fraud"
                   and o["already_confirmed_fraud"] == "0"]

    lines = ["# QA report: labels vs. the answer key\n",
             "The answer key is the truth from project 1. Real teams check labels with a second "
             "reviewer and with later outcomes instead.\n",
             f"- Cases labeled: **{len(rows)}**",
             f"- Decided (not sent for more info): **{len(decided)}**",
             f"- Correct among decided: **{len(right)} of {len(decided)} ({100 * len(right) // max(1, len(decided))}%)**",
             f"- Fraud found that had not been confirmed before: **{len(newly_found)}** cases\n",
             "## Accuracy by confidence\n", "| Confidence | Cases | Correct |", "|---|---|---|"]
    for c in ("High", "Medium", "Low"):
        grp = [o for o in decided if o["confidence"] == c]
        if grp:
            ok = sum(o["label"] == o["truth"] for o in grp)
            lines.append(f"| {c} | {len(grp)} | {ok} ({100 * ok // len(grp)}%) |")

    labels = ["synthetic_identity", "identity_theft", "not_fraud", "needs_more_info"]
    truths = ["synthetic_identity", "identity_theft", "not_fraud"]
    lines += ["\n## My label (rows) vs. the truth (columns)\n",
              "| | " + " | ".join(truths) + " |", "|---|" + "---|" * len(truths)]
    for lab in labels:
        lines.append(f"| {lab} | " + " | ".join(
            str(sum(o["label"] == lab and o["truth"] == t for o in rows)) for t in truths) + " |")

    misses = [o for o in rows if o["label"] not in (o["truth"], "needs_more_info")]
    unsure = [o for o in rows if o["label"] == "needs_more_info"]
    lines += ["\n## Cases the guide got wrong\n"]
    if not misses:
        lines.append("None.")
    for o in misses:
        lines.append(f"- **{o['case_id']}**: labeled {o['label']} ({o['confidence']}), truth was "
                     f"{o['truth_detail']}. Reason given: {o['reason']}")
    lines += ["\n## Cases sent for more info\n"]
    if not unsure:
        lines.append("None.")
    for o in unsure:
        lines.append(f"- **{o['case_id']}**: truth was {o['truth_detail']}.")
    # Same guide on every flagged application, so the 50 aren't cherry-picked
    with open(ALL_FLAGGED, newline="") as f:
        everyone = list(csv.DictReader(f))
    full = [(label_case(r)[0], family(truth[r["app_id"]])) for r in everyone]
    f_decided = [x for x in full if x[0] != "needs_more_info"]
    f_right = sum(lab == t for lab, t in f_decided)
    f_unsure = [x for x in full if x[0] == "needs_more_info"]
    lines += ["\n## The same guide on all flagged applications\n",
              f"- Flagged applications (score 25+): **{len(full)}**",
              f"- Decided: **{len(f_decided)}**, correct: **{f_right} ({100 * f_right / max(1, len(f_decided)):.1f}%)**",
              f"- Sent for more info: **{len(f_unsure)}** "
              f"({sum(t != 'not_fraud' for _, t in f_unsure)} of them were really fraud)",
              "\nThis is fake data that I designed, so it is far cleaner than real casework. The point is the "
              "method: written rules, a reason for every label, a confidence level, and a check of the "
              "labels afterwards. On real data, expect the \"needs more info\" pile and the error rate to be "
              "much bigger."]
    with open(QA, "w") as f:
        f.write("\n".join(lines) + "\n")
    print("\n".join(lines[:8]))
    print(f"Saved {QA}")


if __name__ == "__main__":
    main()
