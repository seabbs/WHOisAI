#!/usr/bin/env -S uv run --with matplotlib --with pillow --script
"""Person in the loop, twilight and dark factory as networks of people and bots.

Usage:
    ./scripts/workflows-network.py

Each row is one way a change reaches main, drawn with Sam, seabbs-bot,
seabbs-review-bot and a crowd of agents, in the style of
scripts/munster-title.py. Step labels match the old text-only figure.
Writes figures/workflows-network.png.
"""

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch, Polygon
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parent.parent
TEAL, SLATE, BRICK = "#1f6f8b", "#4a5899", "#b5432f"
GREY, INK = "#8a8f98", "#333333"
plt.rcParams.update({"font.family": "DejaVu Sans"})


def avatar(ax, path, x, y, size, ring, alpha=1.0):
    """Draw a round avatar with a coloured ring centred on (x, y)."""
    im = Image.open(ROOT / "figures" / path).convert("RGBA")
    im = im.resize((300, 300))
    mask = Image.new("L", im.size, 0)
    ImageDraw.Draw(mask).ellipse((0, 0, 299, 299), fill=int(255 * alpha))
    im.putalpha(mask)
    ax.add_patch(plt.Circle((x, y), size / 2 * 1.09, color=ring, zorder=4,
                            alpha=alpha))
    ax.imshow(np.asarray(im), extent=(x - size / 2, x + size / 2,
                                      y - size / 2, y + size / 2),
              zorder=5, aspect="auto")


def bubble(ax, x, y, colour, tail, w=0.62, h=0.3):
    """A chat bubble with three dots, its tail pointing to (tail)."""
    ax.add_patch(FancyBboxPatch((x - w / 2, y - h / 2), w, h,
                                boxstyle="round,pad=0.02,rounding_size=0.13",
                                facecolor="white", edgecolor=colour, lw=2,
                                zorder=6))
    tx = x + np.sign(tail[0] - x) * 0.08
    ax.add_patch(Polygon([(tx - 0.07, y - h / 2 + 0.01),
                          (tx + 0.07, y - h / 2 + 0.01), tail],
                         closed=True, facecolor="white", edgecolor=colour,
                         lw=2, zorder=5))
    for dx in (-0.14, 0, 0.14):
        ax.add_patch(plt.Circle((x + dx, y), 0.04, color=colour, zorder=7))


def tick(ax, x, y, colour=TEAL, r=0.13):
    ax.add_patch(plt.Circle((x, y), r, color=colour, zorder=8))
    ax.text(x, y - 0.005, "✓", ha="center", va="center", fontsize=12,
            color="white", fontweight="bold", zorder=9)


def card(ax, x, y, lines, colour, w=0.95):
    """A small card, such as a pull request or a list of checks."""
    h = 0.2 + 0.2 * len(lines)
    ax.add_patch(FancyBboxPatch((x - w / 2, y - h / 2), w, h,
                                boxstyle="round,pad=0.02,rounding_size=0.08",
                                facecolor="white", edgecolor=colour, lw=2,
                                zorder=3))
    for k, s in enumerate(lines):
        ax.text(x, y + h / 2 - 0.2 - 0.2 * k, s, ha="center", va="center",
                fontsize=12, color=colour, fontweight="bold", zorder=4)


def arrow(ax, p, q, colour, rad=0.0, lw=2, ls="-"):
    ax.add_patch(FancyArrowPatch(p, q, arrowstyle="-|>", mutation_scale=14,
                                 color=colour, lw=lw, ls=ls, zorder=2,
                                 connectionstyle=f"arc3,rad={rad}"))


def crowd(ax, x, y, n=4, seed=0):
    """A few agents linked to each other, behind the bot."""
    rng = np.random.default_rng(seed)
    pts = np.array([(x + 0.38 * np.cos(a), y + 0.3 * np.sin(a))
                    for a in np.linspace(0.3, np.pi - 0.3, n)])
    pts += rng.uniform(-0.04, 0.04, pts.shape)
    for i in range(n - 1):
        ax.plot(*pts[[i, i + 1]].T, color=SLATE, lw=1, alpha=0.5, zorder=1)
    for px, py in pts:
        ax.plot([px, x], [py, y - 0.42], color=SLATE, lw=1, alpha=0.4,
                zorder=1)
    for i, (px, py) in enumerate(pts):
        bot = "seabbs-bot.jpg" if i % 2 else "seabbs-review-bot.jpg"
        avatar(ax, bot, px, py, 0.26, SLATE, alpha=0.85)


def issues(ax, x, y, colour):
    """A small stack of issue cards."""
    for k, n in enumerate(["#12", "#9", "#4"]):
        dx, dy = 0.08 * (2 - k), 0.08 * (2 - k)
        ax.add_patch(FancyBboxPatch((x - 0.3 + dx, y - 0.18 + dy), 0.6, 0.36,
                                    boxstyle="round,pad=0.02,rounding_size=0.06",
                                    facecolor="white", edgecolor=colour, lw=2,
                                    zorder=3 + k))
    ax.text(x - 0.0, y - 0.0, "issue", ha="center", va="center", fontsize=12,
            color=colour, fontweight="bold", zorder=7)


W, ROW = 16.4, 2.6
fig = plt.figure(figsize=(W, 3 * ROW))
ax = fig.add_axes([0, 0, 1, 1])
ax.set_xlim(0, W)
ax.set_ylim(0, 3 * ROW)
ax.set_aspect("equal")
ax.axis("off")

XS = [3.8, 6.55, 9.3, 12.05, 14.8]
rows = [
    ("Person in\nthe loop", TEAL,
     ["I open or steer\nevery issue", "I scope a feature\nwith an agent", "Agent writes it,\nI check as it goes",
      "Tests and\nreview agent", "I review\nand merge"]),
    ("Twilight\nfactory", SLATE,
     ["Agents manage issues,\nI add steers", "Agent opens a\npull request", "Tests, AD, JET,\nformat, docs",
      "Review agent", "Person reviews\nand merges"]),
    ("Dark\nfactory", BRICK,
     ["Agents manage issues,\nI add steers", "Agent opens a\npull request",
      "Tests and\nreview agent",
      "Agent merges", "I steer by reading\nthe docs and main"]),
]

for r, (name, colour, steps) in enumerate(rows):
    y0 = (2 - r) * ROW
    yc = y0 + ROW * 0.6
    ax.text(1.15, y0 + ROW / 2 + 0.1, name, ha="center", va="center",
            fontsize=20, color=colour, fontweight="bold", linespacing=1.15)
    tint = {TEAL: "#e8f1f5", SLATE: "#eef0f7", BRICK: "#f8ecea"}[colour]
    ax.add_patch(FancyBboxPatch((0.1, y0 + 0.08), W - 0.2, ROW - 0.16,
                                boxstyle="round,pad=0,rounding_size=0.25",
                                facecolor=tint, edgecolor="none", zorder=-1))
    for k, s in enumerate(steps):
        ax.text(XS[k], y0 + 0.4, s, ha="center", va="center", fontsize=14,
                color=colour, fontweight="bold" if k == 4 else None,
                linespacing=1.2)
        if k < 4:
            arrow(ax, (XS[k] + (1.0 if k == 0 else 0.85), yc),
                  (XS[k + 1] - 0.85, yc), colour)

    if r == 0:
        # Every issue comes from me or is steered by me.
        avatar(ax, "sam.jpg", XS[0] - 0.4, yc, 0.66, BRICK)
        issues(ax, XS[0] + 0.45, yc, TEAL)
    else:
        # Agents manage the issues, and I add steers.
        avatar(ax, "seabbs-bot.jpg", XS[0] - 0.4, yc - 0.05, 0.6, SLATE)
        issues(ax, XS[0] + 0.45, yc - 0.05, colour)
        avatar(ax, "sam.jpg", XS[0] + 0.45, yc + 0.62, 0.34, BRICK)
        ax.plot([XS[0] + 0.45] * 2, [yc + 0.43, yc + 0.25], color=GREY,
                lw=1.4, ls="--", zorder=1)

    if r == 0:
        # Sam and seabbs-bot talk the feature through.
        avatar(ax, "sam.jpg", XS[1] - 0.42, yc - 0.05, 0.62, BRICK)
        avatar(ax, "seabbs-bot.jpg", XS[1] + 0.42, yc - 0.05, 0.56, SLATE)
        bubble(ax, XS[1] - 0.25, yc + 0.5, BRICK, (XS[1] - 0.38, yc + 0.28))
        bubble(ax, XS[1] + 0.5, yc + 0.5, SLATE, (XS[1] + 0.42, yc + 0.28))
        # The bot writes while Sam watches.
        avatar(ax, "seabbs-bot.jpg", XS[2] - 0.25, yc, 0.62, SLATE)
        card(ax, XS[2] + 0.48, yc - 0.05, ["code"], SLATE, w=0.62)
        avatar(ax, "sam.jpg", XS[2] + 0.48, yc + 0.55, 0.34, BRICK)
        ax.plot([XS[2] + 0.48] * 2, [yc + 0.36, yc + 0.12], color=GREY,
                lw=1.4, ls="--", zorder=1)
        # Tests and the review bot.
        card(ax, XS[3] - 0.32, yc, ["tests"], TEAL, w=0.7)
        avatar(ax, "seabbs-review-bot.jpg", XS[3] + 0.4, yc, 0.56, SLATE)
        tick(ax, XS[3] + 0.62, yc + 0.22)
        # Sam reviews and merges.
        avatar(ax, "sam.jpg", XS[4] - 0.2, yc, 0.66, BRICK)
        card(ax, XS[4] + 0.6, yc, ["main"], INK, w=0.6)
        tick(ax, XS[4] + 0.88, yc + 0.17)
    elif r == 1:
        # The bot and its crowd open a pull request.
        crowd(ax, XS[1] - 0.3, yc + 0.32, seed=1)
        avatar(ax, "seabbs-bot.jpg", XS[1] - 0.3, yc - 0.1, 0.56, SLATE)
        card(ax, XS[1] + 0.48, yc - 0.1, ["PR"], SLATE, w=0.5)
        # Automatic checks.
        card(ax, XS[2], yc, ["✓ tests  ✓ AD", "✓ JET  ✓ docs"], TEAL,
             w=1.3)
        # The review bot.
        avatar(ax, "seabbs-review-bot.jpg", XS[3], yc, 0.62, SLATE)
        tick(ax, XS[3] + 0.26, yc + 0.24)
        # A person reviews and merges.
        avatar(ax, "sam.jpg", XS[4] - 0.2, yc, 0.66, BRICK)
        card(ax, XS[4] + 0.6, yc, ["main"], INK, w=0.6)
        tick(ax, XS[4] + 0.88, yc + 0.17)
    else:
        # The bot and its crowd open a pull request.
        crowd(ax, XS[1] - 0.3, yc + 0.32, seed=2)
        avatar(ax, "seabbs-bot.jpg", XS[1] - 0.3, yc - 0.1, 0.56, SLATE)
        card(ax, XS[1] + 0.48, yc - 0.1, ["PR"], SLATE, w=0.5)
        # Tests and the review bot.
        card(ax, XS[2] - 0.32, yc, ["tests"], TEAL, w=0.7)
        avatar(ax, "seabbs-review-bot.jpg", XS[2] + 0.4, yc, 0.56, SLATE)
        tick(ax, XS[2] + 0.62, yc + 0.22)
        # The bot merges.
        avatar(ax, "seabbs-bot.jpg", XS[3] - 0.38, yc, 0.6, SLATE)
        card(ax, XS[3] + 0.4, yc, ["main"], INK, w=0.6)
        tick(ax, XS[3] + 0.68, yc + 0.17)
        # Sam steers from a distance by reading the docs and main.
        card(ax, XS[4] - 0.45, yc, ["docs", "main"], INK, w=0.6)
        avatar(ax, "sam.jpg", XS[4] + 0.45, yc, 0.62, BRICK, alpha=0.75)
        arrow(ax, (XS[4] + 0.1, yc), (XS[4] - 0.12, yc), GREY, lw=1.6,
              ls="--")

out = ROOT / "figures" / "workflows-network.png"
fig.savefig(out, dpi=200, facecolor="white")
print(f"wrote {out}")
