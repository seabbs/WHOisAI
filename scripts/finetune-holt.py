"""Charlotte Holt's issues on bdbv-hub-modelling, by kind and date.

Run with: uv run --with matplotlib scripts/finetune-holt.py
Issues from `gh search issues --repo seabbs/bdbv-hub-modelling
--author ch-holt`, read 6 December 2026. The grouping is ours.
"""

from datetime import date
from pathlib import Path

import matplotlib.dates as mdates
import matplotlib.pyplot as plt

TEAL = "#1f6f8b"
SLATE = "#4a5899"
BRICK = "#b5432f"
GREY = "#6b6b6b"

OUT = Path(__file__).resolve().parent.parent / "figures"
OUT = OUT / "finetune-holt.png"

# (kind, issue, date opened, short label)
ISSUES = [
    ("Ideas to discuss", 538,
     date(2026, 11, 20), "Nowcast first, then the model"),
    ("Ideas to discuss", 1257,
     date(2026, 11, 27), "Are we duplicating hub models?"),
    ("Ideas to discuss", 1443,
     date(2026, 12, 3), "A checkpoint per target"),
    ("Text and figures", 1154, date(2026, 11, 25), "Introduction"),
    ("Text and figures", 1255, date(2026, 11, 27), "First read-through"),
    ("Text and figures", 1288, date(2026, 11, 27), "Figures 1 and 2"),
    ("Text against code", 1267, date(2026, 11, 27),
     "Models planned vs built"),
    ("Text against code", 1300, date(2026, 11, 30),
     "Text does not match code"),
    ("Running it", 1421, date(2026, 12, 3), "GPU run on the cluster"),
]
COLOURS = {
    "Ideas to discuss": TEAL,
    "Text and figures": SLATE,
    "Text against code": BRICK,
    "Running it": GREY,
}

fig, ax = plt.subplots(figsize=(11, 5.6))
rows = sorted(ISSUES, key=lambda x: (x[2], x[1]))
for i, (kind, num, day, label) in enumerate(rows):
    y = len(rows) - 1 - i
    colour = COLOURS[kind]
    ax.scatter(day, y, s=170, color=colour, zorder=3)
    ax.text(day, y, f"   #{num} {label}", va="center",
            fontsize=13, color="#222222")
for kind, colour in COLOURS.items():
    ax.scatter([], [], s=120, color=colour, label=kind)
ax.legend(loc="lower left", frameon=False, fontsize=13)

ax.set_ylim(-0.7, len(rows) - 0.3)
ax.set_xlim(date(2026, 11, 19), date(2026, 12, 9))
ax.xaxis.set_major_locator(mdates.DayLocator(bymonthday=[20, 25, 30, 5]))
ax.xaxis.set_major_formatter(mdates.DateFormatter("%-d %b"))
ax.tick_params(axis="x", labelsize=13, colors=GREY)
ax.set_yticks([])
for side in ("left", "right", "top"):
    ax.spines[side].set_visible(False)
ax.spines["bottom"].set_color(GREY)

fig.savefig(OUT, dpi=150, bbox_inches="tight", facecolor="white")
