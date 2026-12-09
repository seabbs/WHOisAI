#!/usr/bin/env -S uv run --with matplotlib --with pillow --with numpy --script
"""Sam and the bots each eye the tasks still left for people.

Usage:
    ./scripts/what-is-left.py

Writes figures/what-is-left.png.
"""

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import Circle, FancyArrowPatch, FancyBboxPatch
from PIL import Image, ImageDraw

TEAL, SLATE, BRICK, INK = "#1f6f8b", "#4a5899", "#b5432f", "#333333"
root = Path(__file__).resolve().parent.parent / "figures"
out = root / "what-is-left.png"

plt.rcParams.update({"font.family": "DejaVu Sans"})
fig, ax = plt.subplots(figsize=(9, 6.3), dpi=220)
fig.subplots_adjust(0, 0, 1, 1)
ax.set_xlim(0, 90)
ax.set_ylim(5, 68)
ax.set_aspect("equal")
ax.axis("off")


def avatar(cx, cy, r, img, ring):
    im = Image.open(root / img).convert("RGBA")
    side = min(im.size)
    im = im.crop(((im.width - side) // 2, (im.height - side) // 2,
                  (im.width + side) // 2, (im.height + side) // 2))
    im = im.resize((400, 400))
    mask = Image.new("L", (400, 400), 0)
    ImageDraw.Draw(mask).ellipse((0, 0, 399, 399), fill=255)
    im.putalpha(mask)
    ax.imshow(np.asarray(im), extent=(cx - r, cx + r, cy - r, cy + r),
              zorder=3)
    ax.add_patch(Circle((cx, cy), r, fill=False, edgecolor=ring, lw=4,
                        zorder=4))


def bubble(x, y, s, colour):
    ax.text(x, y, s, ha="center", va="center", fontsize=26,
            fontweight="bold", color=colour, zorder=5,
            bbox=dict(boxstyle="round,pad=0.35", fc="white", ec=colour,
                      lw=2.5))


# Sam on the left, the two bots on the right.
avatar(11, 35, 9, "sam.jpg", BRICK)
ax.text(11, 22.5, "Me", ha="center", fontsize=15, fontweight="bold",
        color=BRICK)
avatar(79, 42, 7.5, "seabbs-bot.jpg", SLATE)
avatar(79, 24, 7.5, "seabbs-review-bot.jpg", SLATE)
ax.text(79, 12.5, "My agents", ha="center", fontsize=15,
        fontweight="bold", color=SLATE)
bubble(19, 50, "mine?", BRICK)
bubble(79, 60, "ours\nnext?", SLATE)

# The tasks in the middle, each pulled both ways.
tasks = ["Choosing the question", "Is the model fit for use?",
         "Right-looking but wrong", "Which ideas are good?"]
for i, t in enumerate(tasks):
    y = 55 - i * 12
    ax.add_patch(FancyBboxPatch((30, y - 4), 30, 8,
                                boxstyle="round,pad=0,rounding_size=1.5",
                                fc="#e8f1f5", ec=TEAL, lw=2, zorder=2))
    ax.text(45, y, t, ha="center", va="center", fontsize=12.5,
            color=TEAL, zorder=3)
    ax.text(62.5, y, "?", ha="center", va="center", fontsize=20,
            fontweight="bold", color=INK)
    for x0, x1, c in [(20.5, 29.5, BRICK), (70.5, 60.5, SLATE)]:
        ax.add_patch(FancyArrowPatch(
            (x0, 35 if c == BRICK else 34), (x1, y),
            arrowstyle="-|>", mutation_scale=16, color=c, lw=1.6,
            alpha=0.55, connectionstyle="arc3,rad=0.1", zorder=1))

fig.savefig(out, facecolor="white")
