"""Draw the response timeline (Figure `fig:timeline`) as a vector PDF.

Run from the project root:  python tools/make_timeline.py
Output: paper/figures/timeline.pdf

Every event below is typed from data/writer_s4.csv; the key of the supporting source is in the comment beside it.
Day 0 is 30 November 2026, so day n is n December 2026. Grey-safe: marker shape and lane position carry the
meaning, and every event has a direct text label.
"""
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

matplotlib.rcParams["pdf.fonttype"] = 42  # embed text as real (vector) fonts
matplotlib.rcParams["font.family"] = "DejaVu Sans"

OUT = Path(__file__).resolve().parent.parent / "paper" / "figures" / "timeline.pdf"

# (day, label). Day = days after 30 Nov 2026.
GOVERNMENT = [  # circles
    (1, "UK NCSC"),                       # C102, 1 Dec
    (2, "NSA press\nrelease"),            # C005, 2 Dec
    (2, "US joint\nstatement"),           # C004 (ONCD, NSA, CISA), 2 Dec
    (2, "Australia ASD"),                 # C104, 2 Dec
    (3, "Germany BSI"),                   # C103, 3 Dec
    (3, "NIST"),                          # C101, 3 Dec
    (3, "NY DFS letter"),                # C108, 3 Dec
    (4, "France ANSSI"),                  # C107, 4 Dec
    (4, "Singapore\nCSA"),                 # C106, 4 Dec
    (5, "Canada\nCyber Centre"),          # C105, 5 Dec
]
CONGRESS = [  # triangles
    (3, "House hearing\nnotice"),         # C109, 3 Dec (hearing set for 10 Dec)
    (9, "House\nDemocrats"),              # C110, 9 Dec
]
INDUSTRY = [  # squares
    (1, "Cloudflare\nanalysis"),          # C208, 1 Dec
    (2, "AWS"),                           # C209, 2 Dec
    (2, "Joint\ncompany\nstatement"),      # C201, C204, 2 Dec
    (3, "Cloudflare\n2027 plan"),         # C207, 3 Dec
    (3, "Google\n(Chrome, GTS,\nblog post)"),  # C211 and C212 (Chrome), C213 (GTS), C203 (post), 3 Dec
    (3, "Let's Encrypt"),                 # C216, 3 Dec
    (3, "Meta added\nto statement"),  # C204, after 21:53 UTC on 3 Dec
    (3, "Mozilla"),                       # C215, 3 Dec
    (4, "Google Cloud"),                  # C214, 4 Dec
    (4, "Microsoft Edge,\nroot program"),  # C217, C218, 4 Dec
    (5, "Anthropic and\nOpenAI"),         # C206, 5 Dec
    (7, "DigiCert"),                      # C222, 7 Dec
    (8, "Anthropic\nusage policy"),       # C220, 8 Dec
    (8, "Microsoft\npresident"),          # C219, 8 Dec
]
RESEARCH_ABOVE = (0, "Lattice\npapers")                 # C001 (30 Nov, by repository date)
RESEARCH_BELOW = (0, "29 Jul:\nHAWK team\nwithdrew")    # C133, 29 July 2026 (earlier event)

DAY_LABELS = ["30 Nov", "1 Dec", "2 Dec", "3 Dec", "4 Dec", "5 Dec", "6 Dec", "7 Dec", "8 Dec", "9 Dec"]
FS = 6.0            # font size in points
LINE = 0.105        # inches per text line
GAP = 0.05          # inches between entries
DAYW = 0.70         # inches per day
UP, DOWN = 0.95, 1.20   # inches above and below the date axis
PAD = 0.12


def stack(ax, events, marker, direction, cursor):
    """Place events day by day, growing away from the axis (direction +1 up, -1 down).
    y is measured in inches because the axes fill the figure and the y range equals its height."""
    for day, label in events:
        n = label.count("\n") + 1
        y = cursor.get(day, 0.17)
        if direction > 0:
            top, mid = y + n * LINE, y + n * LINE - 0.5 * LINE
            ax.text(day - 0.36, top, label, fontsize=FS, va="top", ha="left", linespacing=1.0)
            cursor[day] = y + n * LINE + GAP
        else:
            top, mid = -y, -y - 0.5 * LINE
            ax.text(day - 0.36, top, label, fontsize=FS, va="top", ha="left", linespacing=1.0)
            cursor[day] = y + n * LINE + GAP
        ax.plot(day - 0.45, mid, marker, color="black", markersize=3.6, markeredgewidth=0.7,
                markerfacecolor="white" if marker == "s" else "black")


def main():
    fig, ax = plt.subplots(figsize=(10 * DAYW, UP + DOWN + 2 * PAD))
    ax.set_position([0, 0, 1, 1])
    ax.set_xlim(-0.5, 9.5)
    ax.set_ylim(-DOWN - PAD, UP + PAD)
    ax.axis("off")
    ax.plot([-0.5, 9.5], [0, 0], color="black", linewidth=0.8)
    for d, lab in enumerate(DAY_LABELS):
        ax.plot([d, d], [-0.03, 0.03], color="black", linewidth=0.8)
        ax.text(d, 0.045, lab, fontsize=FS, ha="center", va="bottom", fontweight="bold")
    up, down = {}, {}
    stack(ax, GOVERNMENT, "o", +1, up)
    stack(ax, CONGRESS, "^", +1, up)
    stack(ax, INDUSTRY, "s", -1, down)
    stack(ax, [RESEARCH_ABOVE], "D", +1, up)
    stack(ax, [RESEARCH_BELOW], "D", -1, down)
    ax.text(9.5, UP + PAD - 0.01, "Government and legislature (circle, triangle)", fontsize=FS, style="italic",
            ha="right", va="top")
    ax.text(9.5, -DOWN - PAD + 0.01, "Companies (square); research events (diamond)", fontsize=FS, style="italic",
            ha="right", va="bottom")
    OUT.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(OUT)


if __name__ == "__main__":
    main()
