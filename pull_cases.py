"""
Step 1: build a review queue of about 50 flagged applications, with the evidence an
analyst needs for each one, all in one row.

Reads the database from project 1. If it isn't there yet, this builds it first.
The cases are picked only from what an analyst can see (rule flags and scores),
never from the answer key.

Output: output/case_queue.csv
"""
import csv
import os
import random
import sqlite3
import subprocess
import sys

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


P1 = _find_project_1()
P1_DB = os.path.join(P1, "fraud.db")
OUT = os.path.join(HERE, "output", "case_queue.csv")
ALL_OUT = os.path.join(HERE, "output", "all_flagged.csv")
CASES_PER_BUCKET = 10


def ensure_p1_db():
    if not os.path.exists(P1_DB):
        print("Project 1 database not found, building it first...")
        if not os.path.exists(os.path.join(P1, "data", "applications.csv")):
            subprocess.run([sys.executable, "generate_data.py"], cwd=P1, check=True)
        subprocess.run([sys.executable, "run_analysis.py"], cwd=P1, check=True,
                       stdout=subprocess.DEVNULL)
    return sqlite3.connect(P1_DB)


# Everything an analyst would want on one screen. Labeling looks back over all
# the data (unlike the live rules), because labels are made after the fact.
EVIDENCE_SQL = """
WITH cluster_stats AS (
    SELECT c.cluster_id, COUNT(*) AS cluster_apps,
           COUNT(DISTINCT a.last_name) AS cluster_last_names,
           SUM(l.is_fraud) AS cluster_confirmed
    FROM clusters c JOIN applications a USING (app_id) JOIN fraud_labels l USING (app_id)
    GROUP BY c.cluster_id
),
addr AS (
    SELECT street, zip, COUNT(DISTINCT ssn) AS ssns_at_address,
           COUNT(DISTINCT last_name) AS last_names_at_address
    FROM applications GROUP BY street, zip
),
phone AS (
    SELECT phone, COUNT(DISTINCT ssn) AS ssns_on_phone,
           COUNT(DISTINCT last_name) AS last_names_on_phone
    FROM applications GROUP BY phone
),
device AS (
    SELECT device_id, COUNT(DISTINCT ssn) AS ssns_on_device FROM applications GROUP BY device_id
)
SELECT
    a.app_id, a.app_date, a.product, a.requested_amount, a.applicant_age,
    a.state, a.ip_state, a.email_domain, a.email_age_days, a.stated_income,
    a.credit_file_age_months, a.primary_tradelines, a.au_tradelines,
    a.phone_matches_bureau, a.address_matches_bureau,
    f.risk_score, f.r1_ssn_multi_identity, f.r2_thin_file_for_age, f.r3_au_piggyback,
    f.r4_new_email, f.r5_shared_phone_or_device, f.r6_shared_address,
    f.r7_ip_state_mismatch, f.r8_contact_not_on_file,
    ad.ssns_at_address, ad.last_names_at_address,
    ph.ssns_on_phone, ph.last_names_on_phone, dv.ssns_on_device,
    COALESCE(c.cluster_id, '')            AS cluster_id,
    COALESCE(cs.cluster_apps, 1)          AS cluster_apps,
    COALESCE(cs.cluster_last_names, 1)    AS cluster_last_names,
    COALESCE(cs.cluster_confirmed, 0)     AS cluster_confirmed,
    p.status, p.months_on_book, p.months_paid, p.max_utilization_pct, p.first_payment_default,
    l.is_fraud AS already_confirmed_fraud
FROM applications a
JOIN app_flags f USING (app_id)
JOIN loan_performance p USING (app_id)
JOIN fraud_labels l USING (app_id)
JOIN addr ad ON ad.street = a.street AND ad.zip = a.zip
JOIN phone ph ON ph.phone = a.phone
JOIN device dv ON dv.device_id = a.device_id
LEFT JOIN clusters c USING (app_id)
LEFT JOIN cluster_stats cs ON cs.cluster_id = c.cluster_id
WHERE f.risk_score >= 25
"""


def bucket(r):
    """Which signal put this case in the queue. Used to get a mix of case types."""
    if r["cluster_apps"] >= 10 and r["cluster_confirmed"] == 0:
        return "unconfirmed_cluster"
    if r["r1_ssn_multi_identity"]:
        return "ssn_reused"
    if r["r5_shared_phone_or_device"] or r["r6_shared_address"]:
        return "linked_to_others"
    if r["r8_contact_not_on_file"]:
        return "contact_mismatch"
    if r["r2_thin_file_for_age"] or r["r3_au_piggyback"]:
        return "thin_or_piggyback"
    return "other"


def main():
    conn = ensure_p1_db()
    conn.row_factory = sqlite3.Row
    rows = [dict(r) for r in conn.execute(EVIDENCE_SQL)]
    random.seed(7)
    groups = {}
    for r in rows:
        r["queue_reason"] = bucket(r)
        groups.setdefault(r["queue_reason"], []).append(r)
    picked = []
    for name in sorted(groups):
        g = groups[name]
        picked += random.sample(g, min(CASES_PER_BUCKET, len(g)))
    picked.sort(key=lambda r: r["app_id"])
    for i, r in enumerate(picked, start=1):
        r["case_id"] = f"CASE-{i:03d}"

    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    cols = ["case_id", "queue_reason"] + [c for c in rows[0] if c not in ("case_id", "queue_reason")]
    with open(OUT, "w", newline="") as f:
        w = csv.DictWriter(f, cols)
        w.writeheader()
        w.writerows(picked)
    # Also save every flagged app, to test the guide on more than the 50
    with open(ALL_OUT, "w", newline="") as f:
        w = csv.DictWriter(f, [c for c in cols if c != "case_id"])
        w.writeheader()
        w.writerows({k: v for k, v in r.items() if k != "case_id"} for r in rows)
    print(f"{len(rows)} flagged applications scored 25+. Picked {len(picked)} for review -> {OUT}")
    for name in sorted(groups):
        print(f"  {name:18s} {len(groups[name]):4d} flagged, {min(CASES_PER_BUCKET, len(groups[name]))} picked")


if __name__ == "__main__":
    main()
