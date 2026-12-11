"""Recompute every count quoted in Section 5 from data/coding.csv. Usage: python tools/coding_counts.py"""
import csv, collections, pathlib
rows = list(csv.DictReader(open(pathlib.Path(__file__).parent.parent / "data" / "coding.csv", encoding="utf-8")))
LABELS = ["New", "Accelerated", "Restated", "Undetermined"]
group = lambda r: {"G": "government", "I": "industry platforms", "V": "vendors"}[r["row_id"][0]]
C = collections.Counter
print("rows", len(rows), dict(C(r["final_label"] for r in rows)))
for g in ("government", "industry platforms", "vendors"):
    rr = [r for r in rows if group(r) == g]
    print(g, len(rr), {l: sum(r["final_label"] == l for r in rr) for l in LABELS},
          "agree", sum(r["label_pass1"] == r["label_pass2"] for r in rr))
ind = [r for r in rows if group(r) != "government"]
print("industry (I+V)", len(ind), {l: sum(r["final_label"] == l for r in ind) for l in LABELS})
print("agree", sum(r["label_pass1"] == r["label_pass2"] for r in rows), "disagree",
      [(r["row_id"], r["label_pass1"], r["label_pass2"], r["final_label"]) for r in rows if r["label_pass1"] != r["label_pass2"]])
print("final differs from both passes", [r["row_id"] for r in rows if r["final_label"] not in (r["label_pass1"], r["label_pass2"])])
print("override on agreed rows", [r["row_id"] for r in rows if r["label_pass1"] == r["label_pass2"] != r["final_label"]])
nsa = [r for r in rows if r["actor"] == "NSA"]
print("NSA", len(nsa), dict(C(r["final_label"] for r in nsa)))
p256 = [r for r in rows if "P-256" in r["action"]]
print("P-256 in action", [(r["row_id"], r["final_label"]) for r in p256])
print("New rows", [(r["row_id"], r["actor"]) for r in rows if r["final_label"] == "New"])
print("vendor New or Accelerated", [(r["row_id"], r["actor"], r["final_label"]) for r in rows if r["row_id"][0] == "V" and r["final_label"] in ("New", "Accelerated")])
gov = {r["actor"] for r in rows if r["row_id"][0] == "G"}
fix = {"Google Chrome": "Google", "Google Trust Services": "Google"}
co = set()
for r in rows:
    if r["row_id"][0] != "G":
        for a in r["actor"].split(" and "):
            co.add(fix.get(a, a))
print("government bodies", len(gov), sorted(gov))
print("companies and organizations", len(co), sorted(co))
