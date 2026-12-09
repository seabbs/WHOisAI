#!/usr/bin/env -S uv run --with matplotlib --script
"""Schematic of who reads agent work, and in what order.

Usage:
    ./scripts/how-review-order.py

Writes figures/how-review-order.png. Uses the avatars already in figures/.
"""

from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.patches import Circle, FancyArrowPatch

root = Path(__file__).resolve().parent.parent
figs = root / "figures"
out = figs / "how-review-order.png"

teal, slate, brick = "#1f6f8b", "#4a5899", "#b5432f"
ink, muted = "#333333", "#6b7280"
plt.rcParams.update({"font.size": 15, "font.family": "DejaVu Sans"})
fig, ax = plt.subplots(figsize=(12, 4.6), dpi=200)
fig.subplots_adjust(0, 0, 1, 1)
ax.set_xlim(0, 120)
ax.set_ylim(4, 50)
ax.set_aspect("equal")
ax.axis("off")

r = 7.5


def avatar(x, y, img, edge):
    im = plt.imread(figs / img)
    art = ax.imshow(im, extent=(x - r, x + r, y - r, y + r), zorder=2)
    clip = Circle((x, y), r, transform=ax.transData)
    art.set_clip_path(clip)
    ax.add_patch(Circle((x, y), r, fill=False, edgecolor=edge, lw=3,
                        zorder=3))


def label(x, y, head, sub, color):
    ax.text(x, y, head, color=color, ha="center", va="center",
            fontsize=16, fontweight="bold")
    ax.text(x, y - 3.4, sub, color=muted, ha="center", va="top",
            fontsize=13, linespacing=1.3)


def arrow(a, b, color=ink, rad=0.0, lw=2.2):
    ax.add_patch(FancyArrowPatch(
        a, b, arrowstyle="-|>", mutation_scale=22, color=color,
        linewidth=lw, connectionstyle=f"arc3,rad={rad}",
        shrinkA=0, shrinkB=0, zorder=4,
    ))


y = 30
nodes = [
    (10, "sam.jpg", teal, "1. Me", "brief and\nsteers"),
    (35, "seabbs-bot.jpg", slate, "2. seabbs-bot",
     "agent writes,\nopens a PR"),
    (60, "seabbs-review-bot.jpg", brick, "3. Review bot",
     "first reader,\nanother model"),
    (85, "sam.jpg", teal, "4. Me", "short summary,\nthen the diff"),
    (110, "seb.jpg", ink, "5. Colleagues", "review intent,\nnot volume"),
]
for x, img, edge, head, sub in nodes:
    avatar(x, y, img, edge)
    label(x, y - r - 4, head, sub, edge)

for (x0, *_), (x1, *_) in zip(nodes, nodes[1:]):
    arrow((x0 + r + 1, y), (x1 - r - 1, y))

# The agent answers the review bot before I read anything.
k = 0.72 * r
arrow((60 - k, y + k), (35 + k, y + k), brick, rad=0.45)
ax.text(47.5, y + r + 5.5, "fix, or say why not", color=brick,
        ha="center", va="center", fontsize=13)

fig.savefig(out, facecolor="white")
