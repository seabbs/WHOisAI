#!/usr/bin/env -S uv run --with matplotlib --with pillow --script
"""Person in the loop, twilight and dark factory as three loops.

Usage:
    ./scripts/workflows-loops.py

Each way of working is a tilted ring, drawn as a disc with depth and a
shadow, with its five steps around it as a loop. The centre of each ring
shows who does the work: Sam alone, a bot with a few agents, or a bot
with a crowd of agents. Text is set in Alata, the heading font of
samabbott.co.uk, fetched from Google Fonts.
Writes figures/workflows-loops.png.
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



def ring_point(cx, cy, a, b, t):
    return cx + a * np.cos(t), cy + b * np.sin(t)


def ring_arrow(ax, cx, cy, a, b, t0, t1, colour):
    """An arrow along the ring from angle t0 to t1, going clockwise."""
    ts = np.linspace(t0, t1, 40)
    xs, ys = ring_point(cx, cy, a, b, ts)
    ax.plot(xs[:-1], ys[:-1], color=colour, lw=3, zorder=2,
            solid_capstyle="round")
    ax.add_patch(FancyArrowPatch((xs[-3], ys[-3]), (xs[-1], ys[-1]),
                                 arrowstyle="-|>", mutation_scale=22,
                                 color=colour, lw=3, zorder=2))


def disc(ax, cx, cy, a, b, colour):
    """A tilted disc with depth and a soft shadow."""
    light, dark = TINT[colour]
    ax.add_patch(Ellipse((cx, cy - 0.55), 2 * a + 0.6, 2 * b + 0.2,
                         color="#1d2733", alpha=0.06, lw=0, zorder=-3))
    ax.add_patch(Ellipse((cx, cy - 0.22), 2 * a + 0.9, 2 * b + 0.9,
                         color=dark, lw=0, zorder=-2))
    ax.add_patch(Ellipse((cx, cy), 2 * a + 0.9, 2 * b + 0.9, color=light,
                         lw=0, zorder=-1))


def centre_crowd(ax, cx, cy, n, r, seed):
    rng = np.random.default_rng(seed)
    pts = [(cx + r * np.cos(t) * 1.3, cy + r * np.sin(t) * 0.8)
           for t in np.linspace(0, 2 * np.pi, n, endpoint=False)]
    pts = np.array(pts) + rng.uniform(-0.04, 0.04, (n, 2))
    for px, py in pts:
        ax.plot([px, cx], [py, cy], color=SLATE, lw=1, alpha=0.35, zorder=1)
    for i, (px, py) in enumerate(pts):
        bot = "seabbs-bot.jpg" if i % 2 else "seabbs-review-bot.jpg"
        avatar(ax, bot, px, py, 0.32, SLATE, alpha=0.9)


W, H = 23.2, 8.6
fig = plt.figure(figsize=(W, H))
ax = fig.add_axes([0, 0, 1, 1])
ax.set_xlim(0, W)
ax.set_ylim(0, H)
ax.set_aspect("equal")
ax.axis("off")

A, B, CY = 3.1, 2.0, 3.75
ANG = [np.pi / 2 - k * 2 * np.pi / 5 for k in range(5)]
panels = [
    ("Person in the loop", TEAL, 4.0,
     ["I open or steer\nevery issue", "I scope a feature\nwith an agent",
      "Agent writes it,\nI check as it goes", "Tests and\nreview agent",
      "I review\nand merge"]),
    ("Twilight factory", SLATE, 11.6,
     ["Agents manage issues,\nI add steers", "Agent opens a\npull request",
      "Tests, AD, JET,\nformat, docs", "Review agent",
      "Person reviews\nand merges"]),
    ("Dark factory", BRICK, 19.2,
     ["Agents manage issues,\nI add steers", "Agent opens a\npull request",
      "Tests and\nreview agent", "Agent merges",
      "I steer by reading\nthe docs and main"]),
]

for p, (name, colour, cx, steps) in enumerate(panels):
    disc(ax, cx, CY, A, B, colour)
    ax.text(cx, CY + B + 2.25, name, ha="center", va="center", fontsize=30,
            color=colour)
    gap = 0.36
    for k in range(5):
        ring_arrow(ax, cx, CY, A, B, ANG[k] - gap, ANG[(k + 1) % 5] + gap
                   if k < 4 else ANG[0] - 2 * np.pi + gap, colour)
    nodes = [ring_point(cx, CY, A, B, t) for t in ANG]
    for k, ((x, y), s) in enumerate(zip(nodes, steps)):
        if k == 0:
            lx, ly = x, y + 0.85
        elif k in (2, 3):
            lx, ly = x, y - 0.8
        else:
            lx, ly = x - np.sign(x - cx) * 1.6, y + 0.5
        ax.text(lx, ly, s, ha="center", va="center", fontsize=14,
                color=INK if k != 4 else colour, linespacing=1.15, zorder=9,
                bbox=dict(boxstyle="round,pad=0.15", fc="white", ec="none",
                          alpha=0.85))
    (x0, y0), (x1, y1), (x2, y2), (x3, y3), (x4, y4) = nodes
    if p == 0:
        avatar(ax, "sam.jpg", x0 - 0.3, y0, 0.55, BRICK)
        issues(ax, x0 + 0.38, y0, TEAL)
        avatar(ax, "sam.jpg", x1 - 0.3, y1, 0.5, BRICK)
        avatar(ax, "seabbs-bot.jpg", x1 + 0.3, y1, 0.5, SLATE)
        avatar(ax, "seabbs-bot.jpg", x2 - 0.3, y2, 0.5, SLATE)
        card(ax, x2 + 0.35, y2, ["code"], SLATE, w=0.62)
        card(ax, x3 - 0.35, y3, ["tests"], TEAL, w=0.66)
        avatar(ax, "seabbs-review-bot.jpg", x3 + 0.32, y3, 0.5, SLATE)
        tick(ax, x3 + 0.52, y3 + 0.2)
        avatar(ax, "sam.jpg", x4 - 0.3, y4, 0.55, BRICK)
        card(ax, x4 + 0.38, y4, ["main"], INK, w=0.62)
        tick(ax, x4 + 0.66, y4 + 0.15)
        avatar(ax, "sam.jpg", cx, CY - 0.15, 1.0, BRICK)
    else:
        avatar(ax, "seabbs-bot.jpg", x0 - 0.3, y0, 0.5, SLATE)
        issues(ax, x0 + 0.38, y0, colour)
        avatar(ax, "sam.jpg", x0 + 1.0, y0 + 0.05, 0.34, BRICK)
        avatar(ax, "seabbs-bot.jpg", x1 - 0.3, y1, 0.5, SLATE)
        card(ax, x1 + 0.32, y1, ["PR"], SLATE, w=0.5)
        if p == 1:
            card(ax, x2, y2, ["tests · AD", "JET · docs"], TEAL,
                 w=1.25)
            avatar(ax, "seabbs-review-bot.jpg", x3, y3, 0.55, SLATE)
            tick(ax, x3 + 0.22, y3 + 0.22)
            avatar(ax, "sam.jpg", x4 - 0.3, y4, 0.55, BRICK)
            card(ax, x4 + 0.38, y4, ["main"], INK, w=0.62)
            tick(ax, x4 + 0.66, y4 + 0.15)
            avatar(ax, "seabbs-bot.jpg", cx, CY - 0.15, 0.7, SLATE)
            centre_crowd(ax, cx, CY - 0.15, 6, 0.6, seed=1)
            avatar(ax, "sam.jpg", cx + 1.1, CY - 0.9, 0.38, BRICK,
                   alpha=0.9)
        else:
            card(ax, x2 - 0.35, y2, ["tests"], TEAL, w=0.66)
            avatar(ax, "seabbs-review-bot.jpg", x2 + 0.32, y2, 0.5, SLATE)
            tick(ax, x2 + 0.52, y2 + 0.2)
            avatar(ax, "seabbs-bot.jpg", x3 - 0.3, y3, 0.5, SLATE)
            card(ax, x3 + 0.38, y3, ["main"], INK, w=0.62)
            tick(ax, x3 + 0.66, y3 + 0.15)
            card(ax, x4 - 0.35, y4, ["docs", "main"], INK, w=0.6)
            avatar(ax, "sam.jpg", x4 + 0.38, y4, 0.5, BRICK, alpha=0.75)
            avatar(ax, "seabbs-bot.jpg", cx, CY - 0.15, 0.7, SLATE)
            centre_crowd(ax, cx, CY - 0.15, 10, 0.68, seed=2)

out = ROOT / "figures" / "workflows-loops.png"
fig.savefig(out, dpi=150, facecolor="white")
print(f"wrote {out}")
