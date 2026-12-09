#!/usr/bin/env -S uv run --with matplotlib --script
"""Person in the loop, twilight and dark factory workflows for a change to an EpiAware package.

Shares its style with scripts/agents-time.py.

Usage:
    ./scripts/epiaware-workflows.py

Writes figures/epiaware-workflows.png.
"""

from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch

out = Path(__file__).resolve().parent.parent / "figures" / "epiaware-workflows.png"

teal, slate, brick = "#1f6f8b", "#4a5899", "#b5432f"
ink, muted, light, pale = "#333333", "#6b7280", "#e8f1f5", "#eef0f7"
plt.rcParams.update({"font.size": 15, "font.family": "DejaVu Sans"})
fig, ax = plt.subplots(figsize=(11, 4.6), dpi=200)
fig.subplots_adjust(0, 0, 1, 1)
ax.set_xlim(0, 110)
ax.set_ylim(-14, 28)
ax.set_aspect("equal")
ax.axis("off")


def box(x0, y0, x1, y1, edge, fill="white", lw=2):
    ax.add_patch(FancyBboxPatch(
        (x0, y0), x1 - x0, y1 - y0,
        boxstyle="round,pad=0,rounding_size=1.4",
        facecolor=fill, edgecolor=edge, linewidth=lw,
    ))


def text(x, y, s, color=ink, **kw):
    ax.text(x, y, s, color=color, ha="center", va="center",
            linespacing=1.3, **kw)


def arrow(p0, p1, color, lw=3, rad=0.0):
    ax.add_patch(FancyArrowPatch(
        p0, p1, arrowstyle="-|>", mutation_scale=lw * 6, color=color,
        linewidth=lw, connectionstyle=f"arc3,rad={rad}",
    ))


# Two ways a change reaches main.
flows = [
    ("Person in\nthe loop", 15, 27,
     ["I scope a feature\nwith an agent", "Agent writes it,\nI check as it goes",
      "Tests and\nreview agent", "I review\nand merge"]),
    ("Twilight\nfactory", 1, 13,
     ["Agent opens a\npull request", "Tests, AD, JET,\nformat, docs",
      "Review agent", "Person reviews\nand merges"]),
    ("Dark\nfactory", -13, -1,
     ["Agent opens a\npull request", "Tests and\nreview agent",
      "Agent merges", "I steer by reading\nthe docs and main"]),
]
bx0, bx1 = 1, 109
for name, by0, by1, steps in flows:
    box(bx0, by0, bx1, by1, brick, "white")
    text(bx0 + 8, (by0 + by1) / 2, name, brick, fontsize=13,
         fontweight="bold")
    sx0 = bx0 + 17
    sw = (bx1 - sx0 - 2) / len(steps)
    yc = (by0 + by1) / 2
    for k, label in enumerate(steps):
        cx = sx0 + sw * (k + 0.5)
        text(cx, yc, label, brick, fontsize=12,
             fontweight="bold" if k == 3 else None)
        if k < len(steps) - 1:
            arrow((cx + sw * 0.38, yc), (cx + sw * 0.62, yc), brick, 2)

fig.savefig(out, facecolor="white")
