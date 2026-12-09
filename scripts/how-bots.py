#!/usr/bin/env -S uv run --with matplotlib --script
"""Schematic of how the two bots run, from seabbs/dotfiles cloud/.

Usage:
    ./scripts/how-bots.py

Writes figures/how-bots.png.
"""

import tempfile
import urllib.request
from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib import font_manager
from matplotlib.patches import Circle, FancyArrowPatch, FancyBboxPatch

figs = Path(__file__).resolve().parent.parent / "figures"
out = figs / "how-bots.png"

teal, slate, brick = "#1f6f8b", "#4a5899", "#b5432f"
ink, muted = "#1d2733", "#8a8f98"
font = Path(tempfile.gettempdir()) / "Alata-Regular.ttf"
if not font.exists():
    urllib.request.urlretrieve(
        "https://raw.githubusercontent.com/google/fonts/main/ofl/alata/"
        "Alata-Regular.ttf", font)
font_manager.fontManager.addfont(str(font))
plt.rcParams.update({"font.size": 15,
                     "font.family": ["Alata", "DejaVu Sans"]})
fig, ax = plt.subplots(figsize=(12, 6.3), dpi=200)
fig.subplots_adjust(0, 0, 1, 1)
ax.set_xlim(0, 120)
ax.set_ylim(0, 63)
ax.set_aspect("equal")
ax.axis("off")


def box(x0, y0, x1, y1, edge, fill="white", lw=2.2, ls="-"):
    ax.add_patch(FancyBboxPatch(
        (x0, y0), x1 - x0, y1 - y0,
        boxstyle="round,pad=0,rounding_size=1.4",
        facecolor=fill, edgecolor=edge, linewidth=lw, linestyle=ls,
    ))


def text(x, y, s, color=ink, **kw):
    ax.text(x, y, s, color=color, ha="center", va="center",
            linespacing=1.3, **kw)


def arrow(a, b, color=ink):
    ax.add_patch(FancyArrowPatch(
        a, b, arrowstyle="-|>", mutation_scale=20, color=color,
        linewidth=2, shrinkA=0, shrinkB=0,
    ))


w, gap, h = 20.4, 3.5, 15


def avatar(x, y, img, edge, r=3.6):
    im = plt.imread(figs / img)
    art = ax.imshow(im, extent=(x - r, x + r, y - r, y + r), zorder=3)
    art.set_clip_path(Circle((x, y), r, transform=ax.transData))
    ax.add_patch(Circle((x, y), r, fill=False, edgecolor=edge, lw=2.5,
                        zorder=4))


def row(y0, title, edge, fill, steps, img):
    avatar(4.6, y0 + h + 4.6, img, edge)
    ax.text(10, y0 + h + 4.6, title, color=edge, fontsize=17,
            fontweight="normal", va="center")
    x = 1
    for i, (head, sub) in enumerate(steps):
        box(x, y0, x + w, y0 + h, edge, fill)
        text(x + w / 2, y0 + h - 4, head, edge, fontsize=14,
             fontweight="normal")
        text(x + w / 2, y0 + 5, sub, ink, fontsize=11.5)
        if i < len(steps) - 1:
            arrow((x + w, y0 + h / 2), (x + w + gap, y0 + h / 2))
        x += w + gap


row(38, "seabbs-bot worker", slate, "#eef0f7", [
    ("Schedule", "every six hours"),
    ("Cloud session", "Opus reads\nbot-worker.md"),
    ("Scan script", "only Sam's tags\nare tasks"),
    ("Subagents", "one per task,\nbranch and PR"),
    ("Report", "what it did,\nwhat needs Sam"),
], "seabbs-bot.jpg")
row(6, "seabbs-review-bot", brick, "#f7ecea", [
    ("Schedule", "hourly in\nthe cloud"),
    ("Driver", "Sonnet reads\nbot-reviewer.md"),
    ("review-bot.sh", "gates in bash\npick the PRs"),
    ("Reviewer", "Sonnet, read-only,\nno token"),
    ("Script posts", "as the app,\nafter it exits"),
], "seabbs-review-bot.jpg")

# The sandbox around the reviewer: no credential inside it.
sx = 1 + 3 * (w + gap)
box(sx - 1.4, 4.4, sx + w + 1.4, 6 + h + 1.6, brick, "none", lw=1.6,
    ls="--")
ax.text(sx + w / 2, 2.2, "bwrap sandbox", color=brick, fontsize=12,
        ha="center", va="center")

fig.savefig(out, facecolor="white")
