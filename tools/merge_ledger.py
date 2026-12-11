"""Rebuild data/refs_ledger.csv from data/hunt/*.csv plus data/verify/*.csv.

The ledger is generated: edit the hunt or verify files, then rerun.
Rows with no verifier result stay 'candidate'. A row is never upgraded here.
data/verify/zz_resolutions.csv (same columns) is read last, for rulings on flagged rows.
"""
import csv, glob, json, os, sys
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "data")
COLS = ("candidate_id,title,url_canonical,publisher,source_type,publish_date,retrieved_date,retrieved_by,"
        "supporting_quote,claim,confidence,status,verifier,verified_date,bibtex_key,authors,venue,doi_or_id").split(",")
EXTRA = ["problem", "verify_note"]
def rows(p):
    with open(p, encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))
led, errs = {}, []
for p in sorted(glob.glob(os.path.join(ROOT, "hunt", "*.csv"))):
    for r in rows(p):
        i = r["candidate_id"]
        if i in led: errs.append(f"duplicate id {i} in {os.path.basename(p)}")
        led[i] = {c: (r.get(c) or "").strip() for c in COLS} | {"status": "candidate"}
for p in sorted(glob.glob(os.path.join(ROOT, "verify", "*.csv"))):
    who = os.path.splitext(os.path.basename(p))[0]
    for v in rows(p):
        i = v["candidate_id"]
        if i not in led: errs.append(f"{who}: unknown id {i}"); continue
        st = (v["status"] or "").strip().lower()
        if st not in ("verified", "flagged", "rejected"): errs.append(f"{i}: bad status {st!r}"); continue
        led[i].update(status=st, verifier="verifier-" + who, verified_date=v["verified_date"])
        for c in EXTRA: led[i][c] = (v.get(c) or "").strip()
        if (v.get("field_fixes") or "").strip():
            try: fx = json.loads(v["field_fixes"])
            except ValueError as e: errs.append(f"{i}: bad field_fixes ({e})"); continue
            for k, val in fx.items():
                if k in COLS and k not in ("candidate_id", "status"): led[i][k] = val if isinstance(val, str) else str(val)
                else: errs.append(f"{i}: field_fixes has unknown column {k}")
with open(os.path.join(ROOT, "refs_ledger.csv"), "w", encoding="utf-8", newline="") as f:
    w = csv.DictWriter(f, COLS + EXTRA, restval=""); w.writeheader()
    w.writerows(led[i] for i in sorted(led))
n = {}
for r in led.values(): n[r["status"]] = n.get(r["status"], 0) + 1
print(len(led), "rows", n)
for e in errs: print("ERROR", e)
sys.exit(bool(errs))
