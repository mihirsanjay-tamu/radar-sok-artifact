"""Desk-reject checks. Run from the project root:

    python tools/preflight.py [compiled.pdf] [--names "Full Name" "University" ...]

Needs `pip install pymupdf` for the PDF checks. --names are strings that must not appear in the PDF.
"""
import argparse, csv, hashlib, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PAPER, TPL = ROOT / "paper", ROOT / "template" / "acmart-primary"
fails, todos = [], []
fail, todo = fails.append, todos.append
sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()


def check_source():
    for f in ("acmart.cls", "ACM-Reference-Format.bst"):
        if sha(PAPER / f) != sha(TPL / f):
            fail(f"{f} differs from the official template")
    if list(PAPER.rglob("acmart-preload-hook.tex")):
        fail("acmart-preload-hook.tex is present")

    main = (PAPER / "main.tex").read_text(encoding="utf-8")
    if r"\documentclass[sigconf,anonymous,review]{acmart}" not in main:
        fail("documentclass is not sigconf,anonymous,review")
    if not re.search(r"\\title(\[[^\]]*\])?\{SoK: ", main):
        fail('title does not begin with "SoK: "')
    for need in (r"\setcopyright", r"\acmDOI", r"\acmISBN", r"\acmConference", r"\begin{CCSXML}", r"\ccsdesc",
                 r"\keywords", r"\section{Open Science}", r"\bibliographystyle{ACM-Reference-Format}"):
        if need not in main:
            fail(f"missing required element: {need}")
    if main.find(r"\section{Open Science}") < main.find(r"\bibliography{"):
        fail("Open Science must come after the references")
    if "Do Not Use This Code" in main:
        todo("CCS concepts are still the template placeholder")

    banned = (r"\\(usepackage|RequirePackage|vspace|vskip|baselinestretch|linespread|setlength|addtolength|fontsize|"
              r"selectfont|tiny|scriptsize|footnotesize|small|geometry|newgeometry|titlespacing|titleformat|"
              r"enlargethispage|resizebox|scalebox|setlist|settopmatter|renewcommand|pagestyle|begin\{acks\})(?![A-Za-z])")
    cites = set()
    for f in [PAPER / "main.tex", *sorted((PAPER / "sections").glob("*.tex"))]:
        for n, raw in enumerate(f.read_text(encoding="utf-8").splitlines(), 1):
            line, at = re.sub(r"(?<!\\)%.*", "", raw), f"{f.name}:{n}"
            if m := re.search(banned, line):
                fail(f"{at} banned command {m.group(0)}")
            if "\u2014" in line or "---" in line:
                fail(f"{at} em dash")
            if re.match(r"\s*(\\noindent\s*)?(\\(textbf|textit|emph)\{|\{\\(bf|it|bfseries|itshape))", line):
                todo(f"{at} starts with bold/italic text: make sure it is not a fake heading")
            if r"\includegraphics" in line and "alt=" not in f.read_text(encoding="utf-8")[
                    f.read_text(encoding="utf-8").find(line.strip()):][:2500]:
                fail(f"{at} figure without alt text")
            if "TODO" in line:
                todo(f"{at} TODO")
            for g in re.findall(r"\\cite\w*(?:\[[^\]]*\])*\{([^}]*)\}", line):
                cites |= {k.strip() for k in g.split(",")}

    bib = set(re.findall(r"@\w+\{\s*([^,\s]+)", (PAPER / "references.bib").read_text(encoding="utf-8")))
    with open(ROOT / "data" / "refs_ledger.csv", encoding="utf-8", newline="") as fh:
        ok = {r["bibtex_key"] for r in csv.DictReader(fh) if r["status"] == "verified" and r["bibtex_key"]}
    for k in sorted(cites - bib):
        fail(f"cited but not in references.bib: {k}")
    for k in sorted(cites - ok):
        fail(f"cited but not verified in the ledger: {k}")


def check_pdf(path, names):
    import pymupdf
    doc, ref = pymupdf.open(path), pymupdf.open(TPL / "samples" / "sigconf.pdf")
    size = lambda p: (round(p.rect.width), round(p.rect.height))
    fonts = lambda d: {f[3].split("+")[-1] for p in d for f in p.get_fonts()}
    if any(size(p) != size(ref[0]) for p in doc):
        fail(f"page size differs from ACM's sample {size(ref[0])}")
    if not any("Libertine" in f or "Libertinus" in f for f in fonts(doc)):
        fail("ACM Libertine font not found")
    if extra := fonts(doc) - fonts(ref):
        todo(f"fonts not in ACM's sample (check figures): {sorted(extra)}")

    texts = [p.get_text() for p in doc]
    heading = lambda w: next(((i, p) for i, p in enumerate(doc) if re.search(rf"(?m)^([A-Z0-9]+\s+)?{w}\s*$", texts[i])), None)
    refs, osci = heading("References"), heading("Open Science")
    if not refs:
        fail("no References heading found")
    else:
        i, p = refs
        words = p.get_text("words")
        y, x = next((w[1], w[0]) for w in words if w[4] == "References")
        at_top = x < p.rect.width / 2 and y < 110
        body = i if at_top else i + 1
        print(f"body ends on page {body} of 12; {len(doc)} pages in total")
        if body > 12:
            fail(f"body runs to page {body}, limit 12")
        if len(doc) - 12 > 10:
            fail(f"{len(doc)} pages in total, limit 22")
        if len(doc) - i > 10:
            todo("references and appendices span more than 10 pages: check the split by eye")
    if not osci or (refs and osci[0] < refs[0]):
        fail("Open Science appendix missing or before the references")
    if "SoK:" not in texts[0]:
        fail("title on page 1 lacks SoK:")
    meta = {k: v for k, v in doc.metadata.items() if v}
    print("PDF metadata:", meta)
    blob = " ".join(texts + [str(meta), doc.get_xml_metadata()]).lower()
    for n in names:
        if n.lower() in blob:
            fail(f"identifying string in the PDF: {n}")


if __name__ == "__main__":
    a = argparse.ArgumentParser()
    a.add_argument("pdf", nargs="?")
    a.add_argument("--names", nargs="*", default=[])
    a = a.parse_args()
    check_source()
    check_pdf(a.pdf, a.names) if a.pdf else todo("no PDF given: page limit, fonts and metadata not checked")
    for t in todos:
        print("TODO ", t)
    for f in fails:
        print("FAIL ", f)
    print(f"{len(fails)} failures, {len(todos)} to do")
    sys.exit(bool(fails))
