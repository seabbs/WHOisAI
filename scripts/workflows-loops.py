#!/usr/bin/env -S uv run --with matplotlib --with pillow --script
"""Person in the loop, twilight and dark factory as three loops.

Usage:
    ./scripts/workflows-loops.py
    ./scripts/workflows-loops.py --banner

Each way of working is a tilted ring, with its five steps around it as a loop. The centre of each ring
shows who does the work: Sam alone, a bot with a few agents, or a bot
with a crowd of agents. Text is set in Alata, the heading font of
samabbott.co.uk, fetched from Google Fonts.
Writes figures/workflows-loops.png. With --banner it drops the step
labels, puts each name under its loop and writes the title and home page
banner, figures/whoisai-title.png.
"""

import sys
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


def centre_crowd(ax, cx, cy, n, r, seed):
    rng = np.random.default_rng(seed)
    pts = [(cx + r * np.cos(t) * 1.3, cy + r * np.sin(t) * 0.8)
           for t in np.linspace(0, 2 * np.pi, n, endpoint=False)]
    pts = np.array(pts) + rng.uniform(-0.04, 0.04, (n, 2))
    for px, py in pts:
        ax.plot([px, cx], [py, cy], color=SLATE, lw=1, alpha=0.35, zorder=1)
    for i, (px, py) in enumerate(pts):
        bot = "seabbs-bot.jpg" if i % 2 else "seabbs-review-bot.jpg"
        avatar(ax, bot, px, py, 0.42, SLATE, alpha=0.9)


BANNER = "--banner" in sys.argv
A, B, CY = 3.1, 2.0, 3.75
W = 23.2
Y0, Y1 = (CY - B - 1.75, CY + B + 1.2) if BANNER else (0, 8.6)
fig = plt.figure(figsize=(W, Y1 - Y0))
ax = fig.add_axes([0, 0, 1, 1])
ax.set_xlim(0, W)
ax.set_ylim(Y0, Y1)
ax.set_aspect("equal")
ax.axis("off")

panels = [
    ("Person in the loop", TEAL, 4.0,
     ["I open every issue", "I scope it\nwith an agent",
      "Agent writes,\nI watch", "Tests and\nreview agent", "I merge"]),
    ("Twilight factory", SLATE, 11.6,
     ["Agents open issues,\nI steer", "Agent opens\na PR",
      "Tests, AD,\nJET, docs", "Review agent", "I merge"]),
    ("Dark factory", BRICK, 19.2,
     ["Agents open issues", "Agent opens\na PR",
      "Tests and\nreview agent", "Agent merges"]),
]


def gate(ax, cx, t, colour):
    """A bar across the ring: work stops here for a person."""
    x, y = ring_point(cx, CY, A, B, t)
    nx, ny = np.cos(t) / A, np.sin(t) / B
    n = np.hypot(nx, ny)
    nx, ny = nx / n * 0.42, ny / n * 0.42
    ax.plot([x - nx, x + nx], [y - ny, y + ny], color=colour, lw=7,
            solid_capstyle="round", zorder=4)


for p, (name, colour, cx, steps) in enumerate(panels):
    n = len(steps)
    ang = [np.pi / 2 - k * 2 * np.pi / n for k in range(n)]
    ny = CY - B - 1.2 if BANNER else CY + B + 2.25
    ax.text(cx, ny, name, ha="center", va="center", fontsize=30,
            color=colour)
    gap = 0.36 if n == 5 else 0.42
    for k in range(n):
        end = ang[k + 1] + gap if k < n - 1 else ang[0] - 2 * np.pi + gap
        ring_arrow(ax, cx, CY, A, B, ang[k] - gap, end, colour)
    nodes = [ring_point(cx, CY, A, B, t) for t in ang]
    for k, ((x, y), s) in enumerate(zip(nodes, steps)):
        if BANNER:
            break
        if abs(x - cx) < 0.5:
            lx, ly = x, y + (0.85 if y > CY else -0.85)
        elif y < CY - 0.5 or abs(y - CY) < 0.3:
            lx, ly = x, y - 0.85
        else:
            lx, ly = x - np.sign(x - cx) * 1.55, y + 0.55
        ax.text(lx, ly, s, ha="center", va="center", fontsize=16,
                color=colour if s == "I merge" else INK, linespacing=1.15,
                zorder=9, bbox=dict(boxstyle="round,pad=0.15", fc="white",
                                    ec="none", alpha=0.85))
    (x0, y0), (x1, y1), (x2, y2), (x3, y3) = nodes[:4]
    if n == 5:
        x4, y4 = nodes[4]
        gate(ax, cx, (ang[3] + ang[4]) / 2, BRICK)
        avatar(ax, "sam.jpg", x4 - 0.3, y4, 0.6, BRICK)
        card(ax, x4 + 0.4, y4, ["main"], INK, w=0.62)
        tick(ax, x4 + 0.68, y4 + 0.15)
    if p == 0:
        avatar(ax, "sam.jpg", x0 - 0.3, y0, 0.55, BRICK)
        issues(ax, x0 + 0.38, y0, TEAL)
        avatar(ax, "sam.jpg", x1 - 0.3, y1, 0.5, BRICK)
        avatar(ax, "seabbs-bot.jpg", x1 + 0.3, y1, 0.5, SLATE)
        avatar(ax, "seabbs-bot.jpg", x2 - 0.3, y2, 0.5, SLATE)
        card(ax, x2 + 0.35, y2, ["code"], SLATE, w=0.62)
        avatar(ax, "sam.jpg", x2 + 0.35, y2 + 0.55, 0.3, BRICK)
        card(ax, x3 - 0.35, y3, ["tests"], TEAL, w=0.66)
        avatar(ax, "seabbs-review-bot.jpg", x3 + 0.32, y3, 0.5, SLATE)
        tick(ax, x3 + 0.52, y3 + 0.2)
        avatar(ax, "sam.jpg", cx, CY - 0.15, 1.3, BRICK)
        continue
    avatar(ax, "seabbs-bot.jpg", x0 - 0.3, y0, 0.5, SLATE)
    issues(ax, x0 + 0.38, y0, colour)
    avatar(ax, "seabbs-bot.jpg", x1 - 0.3, y1, 0.5, SLATE)
    card(ax, x1 + 0.32, y1, ["PR"], SLATE, w=0.5)
    avatar(ax, "seabbs-bot.jpg", cx, CY - 0.15, 0.85, SLATE)
    if p == 1:
        avatar(ax, "sam.jpg", x0 + 1.0, y0 + 0.05, 0.34, BRICK)
        card(ax, x2, y2, ["tests · AD", "JET · docs"], TEAL, w=1.25)
        avatar(ax, "seabbs-review-bot.jpg", x3, y3, 0.55, SLATE)
        tick(ax, x3 + 0.22, y3 + 0.22)
        centre_crowd(ax, cx, CY - 0.15, 6, 0.95, seed=1)
    else:
        card(ax, x2 - 0.35, y2, ["tests"], TEAL, w=0.66)
        avatar(ax, "seabbs-review-bot.jpg", x2 + 0.32, y2, 0.5, SLATE)
        tick(ax, x2 + 0.52, y2 + 0.2)
        avatar(ax, "seabbs-bot.jpg", x3 - 0.3, y3, 0.5, SLATE)
        card(ax, x3 + 0.38, y3, ["main"], INK, w=0.62)
        tick(ax, x3 + 0.66, y3 + 0.15)
        centre_crowd(ax, cx, CY - 0.15, 10, 1.05, seed=2)
        # Outside the loop: I read the docs and main, and steer issues.
        sx, sy = cx - A - 0.2, CY + B + 0.55
        avatar(ax, "sam.jpg", sx, sy, 0.6, BRICK)
        card(ax, sx - 0.75, sy, ["docs", "main"], INK, w=0.6)
        arrow(ax, (sx + 0.32, sy), (x0 - 0.62, y0 + 0.1), BRICK, ls="--")
        if not BANNER:
            ax.text(sx - 0.35, sy - 0.75, "I read docs and\nmain, and steer",
                    ha="center", va="center", fontsize=16, color=BRICK,
                    linespacing=1.15)

out = ROOT / "figures" / ("whoisai-title.png" if BANNER
                          else "workflows-loops.png")
fig.savefig(out, dpi=150, facecolor="white")
print(f"wrote {out}")
