"""Generate paper/references.bib and set bibtex_key for VERIFIED ledger rows only. Never type references by hand."""
import csv, re, sys, os, unicodedata
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
led = list(csv.DictReader(open(os.path.join(D, "data", "refs_ledger.csv"), encoding="utf-8")))
def ascii_(s): return re.sub(r"[^a-z0-9]", "", unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode().lower())
def esc(s):
    s = s.replace("—", " - ").replace("–", "-")
    for a, b in (("&", r"\&"), ("%", r"\%"), ("#", r"\#"), ("_", r"\_"), ("^", r"\^{}")): s = s.replace(a, b)
    return s
out, keys = [], {}
for r in led:
    if r["status"] != "verified": continue
    people = [p.strip() for p in r["authors"].split(";") if p.strip()] or [r["publisher"]]
    ORG = re.compile(r"(Agency|Agence|Agentur|Bundesamt|Centre|Center|Committee|Department|Institute|Group|Initiative|Team|team|Program|Security|Office|Authority|Alliance|Workstream|Anthropic|OpenAI|Apple|Microsoft|Mozilla|DigiCert|Unchained|Google|Cloudflare|AWS|Meta|CISA|NSA|NIST|Administration)")
    isorg = lambda p: bool(ORG.search(p)) or " " not in p
    firstkey = people[0].split("(")[0].strip()
    key = (ascii_(firstkey.split()[-1]) if not isorg(people[0]) else ascii_(firstkey.split()[0])) + (r["publish_date"][:4] or "nd") + r["candidate_id"].lower()
    keys[r["candidate_id"]] = key
    auth = " and ".join(p if p == "others" else ("{%s}" % esc(p) if isorg(p) else esc(p)) for p in people)
    f = [("author", auth), ("title", "{%s}" % esc(r["title"])), ("year", r["publish_date"][:4]),
         ("howpublished", esc(r["venue"] or r["publisher"])), ("url", r["url_canonical"]), ("urldate", "2026-12-09")]
    if r["doi_or_id"]: f.append(("note", esc(r["doi_or_id"])))
    out.append("@misc{%s,\n%s\n}\n" % (key, ",\n".join("  %s = {%s}" % (k, v) for k, v in f if v)))
open(os.path.join(D, "paper", "references.bib"), "w", encoding="utf-8", newline="\n").write("\n".join(out))
# write bibtex_key back into the ledger (preflight reads it there)
rows = list(csv.DictReader(open(os.path.join(D, "data", "refs_ledger.csv"), encoding="utf-8")))
for r in rows: r["bibtex_key"] = keys.get(r["candidate_id"], "")
with open(os.path.join(D, "data", "refs_ledger.csv"), "w", encoding="utf-8", newline="") as f:
    w = csv.DictWriter(f, list(rows[0].keys())); w.writeheader(); w.writerows(rows)
# write keys back into the hunt-independent keymap (ledger is regenerated, so keep keys in their own file)
with open(os.path.join(D, "data", "bibkeys.csv"), "w", encoding="utf-8", newline="") as f:
    w = csv.writer(f); w.writerow(["candidate_id", "bibtex_key"]); w.writerows(sorted(keys.items()))
print(len(out), "entries")
