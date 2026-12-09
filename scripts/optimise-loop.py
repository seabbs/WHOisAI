#!/usr/bin/env -S uv run --with matplotlib --with pillow --script
"""An optimisation loop: agents work to targets set by independent tests.

Usage:
    ./scripts/optimise-loop.py

Agents write code in a loop. Independent tests compare it with a
reference set of existing packages, check it runs on a target platform
and time it. Failures go back to the agents. Agents can't edit the
tests. Writes figures/optimise-loop.png.
"""

import tempfile
import urllib.request
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib import font_manager
from matplotlib.patches import Ellipse, FancyArrowPatch, FancyBboxPatch
from matplotlib.patches import Polygon
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parent.parent
TEAL, SLATE, BRICK = "#1f6f8b", "#4a5899", "#b5432f"
GREY, INK = "#8a8f98", "#1d2733"
TINT = {TEAL: ("#e8f1f5", "#c9dde6"), SLATE: ("#eef0f7", "#d3d8ea"),
        BRICK: ("#f8ecea", "#ecd0ca")}

font = Path(tempfile.gettempdir()) / "Alata-Regular.ttf"
if not font.exists():
    urllib.request.urlretrieve(
        "https://raw.githubusercontent.com/google/fonts/main/ofl/alata/"
        "Alata-Regular.ttf", font)
font_manager.fontManager.addfont(str(font))
plt.rcParams["font.family"] = "Alata"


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
            color="white", fontfamily="DejaVu Sans", zorder=9)


def card(ax, x, y, lines, colour, w=0.95):
    """A small card, such as a pull request or a list of checks."""
    h = 0.2 + 0.2 * len(lines)
    ax.add_patch(FancyBboxPatch((x - w / 2, y - h / 2), w, h,
                                boxstyle="round,pad=0.02,rounding_size=0.08",
                                facecolor="white", edgecolor=colour, lw=2,
                                zorder=3))
    for k, s in enumerate(lines):
        ax.text(x, y + h / 2 - 0.2 - 0.2 * k, s, ha="center", va="center",
                fontsize=12, color=colour, fontweight="normal", zorder=4)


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
            color=colour, fontweight="normal", zorder=7)




W, H = 9.0, 9.0
fig = plt.figure(figsize=(W, H))
ax = fig.add_axes([0, 0, 1, 1])
ax.set_xlim(0, W)
ax.set_ylim(0, H)
ax.set_aspect("equal")
ax.axis("off")

# Reference set of existing packages.
ax.text(1.6, 8.55, "Reference set", ha="center", fontsize=20, color=TEAL)
for k, name in enumerate(["R", "Julia", "Stan"]):
    card(ax, 0.75 + k * 0.85, 7.85, [name], TEAL, w=0.78)

# Agents and the code they write.
ax.text(6.9, 8.55, "Agents", ha="center", fontsize=20, color=SLATE)
avatar(ax, "seabbs-bot.jpg", 6.3, 7.4, 0.75, SLATE)
for k, (dx, dy) in enumerate([(-0.9, 0.35), (-0.95, -0.45), (0.6, 0.55),
                              (0.75, -0.35)]):
    bot = "seabbs-bot.jpg" if k % 2 else "seabbs-review-bot.jpg"
    ax.plot([6.3, 6.3 + dx], [7.4, 7.4 + dy], color=SLATE, lw=1,
            alpha=0.35, zorder=1)
    avatar(ax, bot, 6.3 + dx, 7.4 + dy, 0.36, SLATE, alpha=0.9)
card(ax, 8.15, 7.4, ["new", "code"], SLATE, w=0.8)

# Independent tests, outside the agents' reach.
ax.add_patch(FancyBboxPatch((0.35, 2.35), 8.3, 3.25,
                            boxstyle="round,pad=0,rounding_size=0.3",
                            facecolor=TINT[TEAL][0], edgecolor="none",
                            zorder=-1))
ax.text(4.5, 5.25, "Independent tests and infrastructure", ha="center",
        fontsize=18, color=TEAL)
gates = [("matches the\nreference", 1.75), ("runs on\nthe GPU", 4.5),
         ("faster", 7.25)]
for name, x in gates:
    ax.add_patch(FancyBboxPatch((x - 1.1, 3.35), 2.2, 1.3,
                                boxstyle="round,pad=0,rounding_size=0.15",
                                facecolor="white", edgecolor=TEAL, lw=2.5,
                                zorder=3))
    ax.text(x, 4.0, name, ha="center", va="center", fontsize=17,
            color=INK, zorder=4, linespacing=1.1)
for x in (3.0, 5.75):
    arrow(ax, (x - 0.1, 4.0), (x + 0.35, 4.0), TEAL)
ax.text(4.5, 2.75, "the agents can't change these", ha="center",
        fontsize=14, color=GREY)

# Code in, reference in, failures back to the agents.
arrow(ax, (1.6, 7.45), (1.6, 4.75), TEAL)
arrow(ax, (8.15, 6.85), (8.15, 5.6), SLATE)
arrow(ax, (3.6, 5.6), (5.35, 6.85), BRICK, rad=-0.25)
ax.text(3.3, 6.55, "fail: try again", ha="center", fontsize=15,
        color=BRICK, rotation=0)

# Reward hacking, blocked.
arrow(ax, (6.6, 6.75), (6.6, 5.85), BRICK, ls="--")
ax.text(6.6, 5.9, "✗", ha="center", va="center", fontsize=26,
        color=BRICK, fontfamily="DejaVu Sans", zorder=6)
ax.text(6.4, 6.3, "reward\nhacking", ha="right", va="center",
        fontsize=13, color=BRICK, linespacing=1.05)

# Pass: merge.
arrow(ax, (4.5, 2.35), (4.5, 1.35), TEAL)
card(ax, 4.5, 0.95, ["main"], INK, w=0.95)
tick(ax, 4.9, 1.2)

out = ROOT / "figures" / "optimise-loop.png"
fig.savefig(out, dpi=150, facecolor="white", bbox_inches="tight",
            pad_inches=0.1)
print(f"wrote {out}")
