#!/usr/bin/env bash
# Compile paper/ and run the desk-reject checks. Output: build/main.pdf
# Usage (Git Bash, from the project root): bash tools/build.sh [--names "Full Name" "University"]
# Needs a TeX Live install (lualatex, bibtex) and Python with PyMuPDF; set TEMP_TOOLS to its location.
TEMP_TOOLS="${TEMP_TOOLS:-$HOME/tex-tools}"  # set to a TeX Live + PyMuPDF install
export PATH="$TEMP_TOOLS/tinytex/TinyTeX/bin/windows:$PATH"
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
rm -rf "$ROOT/build" && cp -r "$ROOT/paper" "$ROOT/build" && cd "$ROOT/build" || exit 1
run() { lualatex -interaction=nonstopmode main.tex > out.txt 2>&1; }
run; bibtex main > bib.txt 2>&1; run; run
grep -E '^!|Citation.*undefined|Reference.*undefined|Overfull' main.log | sort | uniq -c | head -20
cd "$ROOT" && "$TEMP_TOOLS/venv/Scripts/python" tools/preflight.py build/main.pdf "$@"
