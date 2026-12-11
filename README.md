# Artifact: SoK on AI-assisted cryptanalysis and the post-quantum response

Public-source data and scripts behind the paper's tables, counts and bibliography.

- `data/refs_ledger.csv`: every cited source with its date, publisher, a short verbatim quote and the claim it supports.
- `data/coding.csv`: the 49 coded response actions with their final labels. `coding_pass1.csv` and `coding_pass2.csv` (and the `_vendors_` files) are the two independent labelling passes. `units.csv` and `units_vendors.csv` define the units.
- `data/hunt/`, `data/verify/`: candidate sources and their verification records.
- `data/snapshots/`: saved text of the pages that the quotes come from.
- `tools/merge_ledger.py`, `tools/make_bib.py`: rebuild the ledger and `paper/references.bib`.
- `tools/coding_counts.py`: prints the counts used in Section 5. `tools/make_timeline.py`: redraws the timeline figure.
- `paper/`: LaTeX source (ACM acmart, compile with LuaLaTeX and BibTeX).

Run from this folder: `python tools/merge_ledger.py && python tools/make_bib.py && python tools/coding_counts.py`.
