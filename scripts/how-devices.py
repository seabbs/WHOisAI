#!/usr/bin/env -S uv run --with matplotlib --script
"""Schematic of one dotfiles repository setting up Claude Code everywhere.

Usage:
    ./scripts/how-devices.py

Writes figures/how-devices.png, 2400 px wide. Uses the avatars already in
figures/.
"""

from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.patches import Circle, FancyArrowPatch, FancyBboxPatch

figs = Path(__file__).resolve().parent.parent / "figures"
out = figs / "how-devices.png"

teal, slate, brick = "#1f6f8b", "#4a5899", "#b5432f"
ink, muted, light = "#333333", "#6b7280", "#e8f1f5"
plt.rcParams.update({"font.size": 15, "font.family": "DejaVu Sans"})
fig, ax = plt.subplots(figsize=(12, 6.6), dpi=200)
fig.subplots_adjust(0, 0, 1, 1)
ax.set_xlim(0, 120)
ax.set_ylim(0, 66)
ax.set_aspect("equal")
ax.axis("off")


def box(x0, y0, x1, y1, edge, fill="white", lw=2.2):
    ax.add_patch(FancyBboxPatch(
        (x0, y0), x1 - x0, y1 - y0,
        boxstyle="round,pad=0,rounding_size=1.6",
        facecolor=fill, edgecolor=edge, linewidth=lw,
    ))


def text(x, y, s, color=ink, **kw):
    ax.text(x, y, s, color=color, ha="center", va="center",
            linespacing=1.3, **kw)


def arrow(a, b, color=ink, ls="-"):
    ax.add_patch(FancyArrowPatch(
        a, b, arrowstyle="-|>", mutation_scale=22, color=color,
        linewidth=2.2, linestyle=ls, shrinkA=0, shrinkB=0,
    ))


def avatar(x, y, img, edge, r=4.2):
    im = plt.imread(figs / img)
    art = ax.imshow(im, extent=(x - r, x + r, y - r, y + r), zorder=3)
    art.set_clip_path(Circle((x, y), r, transform=ax.transData))
    ax.add_patch(Circle((x, y), r, fill=False, edgecolor=edge, lw=2.5,
                        zorder=4))


# Centre: the dotfiles repository and what it carries.
cx0, cx1, cy0, cy1 = 42, 78, 20, 46
box(cx0, cy0, cx1, cy1, teal, teal)
text(60, 40.5, "seabbs/dotfiles", "white", fontsize=18, fontweight="bold")
text(60, 32, "CLAUDE.md, settings, hooks,\ncommands, setup scripts,\n"
     "bot prompts and scripts", "white", fontsize=12.5)
text(60, 24.5, "+ seabbs/skills", "#d6e7ee", fontsize=12.5)

# Four places. The laptop, archie and the cloud get the setup from the
# repository; the phone holds none and reaches archie instead.
w, h = 31, 20
places = [
    (1, 44, "Laptop", "Mac setup script,\nlaunchd jobs", slate,
     ["sam.jpg"]),
    (88, 44, "archie", "always-on Linux box,\ncron, tmux sessions",
     slate, ["seabbs-bot.jpg"]),
    (1, 2, "Cloud sessions", "clone the repository,\nread a prompt file",
     slate, ["seabbs-bot.jpg", "seabbs-review-bot.jpg"]),
    (88, 2, "Phone", "reaches archie over\na private network", muted,
     ["sam.jpg"]),
]
rings = {"sam.jpg": ink, "seabbs-bot.jpg": slate,
         "seabbs-review-bot.jpg": brick}
for x0, y0, name, sub, edge, faces in places:
    box(x0, y0, x0 + w, y0 + h, edge,
        "#eef0f7" if edge == slate else "#f3f4f6")
    tx = x0 + (w - 9.5) / 2
    text(tx, y0 + h - 5, name, edge, fontsize=16, fontweight="bold")
    text(tx, y0 + 6.5, sub, ink, fontsize=11.5)
    for i, img in enumerate(faces):
        # A second avatar stacks under the first.
        avatar(x0 + w - 5.2, y0 + h - 5.2 - i * 9.6, img, rings[img])

# Links from the repository to each machine that holds the setup.
arrow((cx0, cy1 - 2), (1 + w, 52), teal)
arrow((cx1, cy1 - 2), (88, 52), teal)
arrow((cx0, cy0 + 2), (1 + w, 14), teal)
# The phone holds no setup. It reaches archie instead.
arrow((103.5, 22), (103.5, 44), muted, ls="--")

fig.savefig(out, facecolor="white")
