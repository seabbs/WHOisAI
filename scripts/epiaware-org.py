#!/usr/bin/env -S uv run --with matplotlib --script
"""Schematic of the EpiAware org: one kit feeding the packages that adopt it.

The ten packages are those whose test/Project.toml lists the kit.

Shares its style with scripts/agents-time.py.

Usage:
    ./scripts/epiaware-org.py

Writes figures/epiaware-org.png.
"""

from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch

out = Path(__file__).resolve().parent.parent / "figures" / "epiaware-org.png"

teal, slate, brick = "#1f6f8b", "#4a5899", "#b5432f"
ink, muted, light, pale = "#333333", "#6b7280", "#e8f1f5", "#eef0f7"
plt.rcParams.update({"font.size": 15, "font.family": "DejaVu Sans"})
fig, ax = plt.subplots(figsize=(11, 7.2), dpi=200)
fig.subplots_adjust(0, 0, 1, 1)
ax.set_xlim(0, 110)
ax.set_ylim(0, 72)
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


# The kit.
kx0, kx1, ky0, ky1 = 1, 33, 20, 64
box(kx0, ky0, kx1, ky1, teal, teal)
kc = (kx0 + kx1) / 2
text(kc, 58.5, "EpiAware\nPackageTools", "white", fontsize=17,
     fontweight="bold")
parts = ["Templates for CI,\ndocs and tests", "22 written\nstandards",
         "Shared quality\nand AD checks", "Agent files point\nto the docs"]
for i, label in enumerate(parts):
    y1 = 51.5 - i * 7.8
    box(kx0 + 2, y1 - 6.4, kx1 - 2, y1, "white", light, lw=1)
    text(kc, y1 - 3.2, label, teal, fontsize=13)

# The packages.
pkgs = [
    "ComposedDistributions", "ConvolvedDistributions",
    "LoweredDistributions",
    "ModifiedDistributions", "ReparameterisedDistributions",
    "DistributionsInference", "ComposableTuringIDModels",
    "ComposableRecurrences", "ScoringRules", "EpiAwareADTools",
]
px0, px1, py1 = 50, 109, 66
pw = (px1 - px0 - 1.4) / 2
ph, gap = 8, 1.4
for i, name in enumerate(pkgs):
    row, col = divmod(i, 2)
    x0 = px0 + col * (pw + 1.4)
    y1 = py1 - row * (ph + gap)
    box(x0, y1 - ph, x0 + pw, y1, slate, pale, lw=1.5)
    text(x0 + pw / 2, y1 - ph / 2, name + ".jl", slate, fontsize=11,
         fontweight="bold")
pyb = py1 - 5 * (ph + gap) + gap

# Kit to packages.
arrow((kx1 + 0.5, 50), (px0 - 1, 50), teal, 4)
text((kx1 + px0) / 2, 56, "scaffold once", teal, fontsize=13)
arrow((kx1 + 0.5, 36), (px0 - 1, 36), teal, 4)
text((kx1 + px0) / 2, 42, "weekly sync\nopens a PR", teal, fontsize=13)
arrow((px0 - 1, 24), (kx1 + 0.5, 24), muted, 2.5)
text((kx1 + px0) / 2, 28.5, "fixes go back\ninto the kit", muted,
     fontsize=13)

# Checks and review on each change.
bx0, bx1, by0, by1 = 1, 109, 1, 13
box(bx0, by0, bx1, by1, brick, "white")
steps = ["Agent opens a\npull request", "Tests, AD, JET,\nformat, docs build",
         "Review agent", "Person reviews\nand merges"]
sw = (bx1 - bx0 - 4) / len(steps)
for i, label in enumerate(steps):
    cx = bx0 + 2 + sw * (i + 0.5)
    text(cx, (by0 + by1) / 2, label, brick, fontsize=13,
         fontweight="bold" if i == 3 else None)
    if i < len(steps) - 1:
        arrow((cx + sw * 0.36, 7), (cx + sw * 0.64, 7), brick, 2)
arrow(((px0 + px1) / 2, pyb - 0.5), ((px0 + px1) / 2, by1 + 0.5), brick,
      2.5)
text((px0 + px1) / 2 + 13, (pyb + by1) / 2, "on each change", brick,
     fontsize=13)

fig.savefig(out, facecolor="white")
print(out)
