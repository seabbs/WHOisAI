#!/usr/bin/env -S uv run --with matplotlib --script
"""What ComposableRecurrences.jl does, as a schematic.

Operators (a recurrence for the renewal, a convolution for the delay)
and extensions compose into one model. Its gradient runs on the
automatic differentiation backends the package tests, on CPU and GPU.
Wording follows the package README.

Usage:
    ./scripts/recurrences-schematic.py

Writes figures/recurrences-schematic.png.
"""

import tempfile
import urllib.request
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from matplotlib import font_manager
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch

ROOT = Path(__file__).resolve().parent.parent
TEAL, SLATE, BRICK = "#1f6f8b", "#4a5899", "#b5432f"
INK, GREY = "#1d2733", "#8a8f98"

font = Path(tempfile.gettempdir()) / "Alata-Regular.ttf"
if not font.exists():
    urllib.request.urlretrieve(
        "https://raw.githubusercontent.com/google/fonts/main/ofl/alata/"
        "Alata-Regular.ttf", font)
font_manager.fontManager.addfont(str(font))
plt.rcParams["font.family"] = "Alata"


def chip(ax, x, y, s, colour, w, h=0.55, size=19, fill="white"):
    ax.add_patch(FancyBboxPatch((x - w / 2, y - h / 2), w, h,
                                boxstyle="round,pad=0,rounding_size=0.1",
                                facecolor=fill, edgecolor=colour, lw=2.2))
    ax.text(x, y, s, ha="center", va="center", fontsize=size,
            color=colour if fill == "white" else "white")


def arrow(ax, p, q, colour=INK):
    ax.add_patch(FancyArrowPatch(p, q, arrowstyle="-|>", mutation_scale=22,
                                 color=colour, lw=2.4))


W, H = 16.0, 4.0
fig = plt.figure(figsize=(W, H))
ax = fig.add_axes([0, 0, 1, 1])
ax.set_xlim(0, W)
ax.set_ylim(0, H)
ax.set_aspect("equal")
ax.axis("off")

# Operators and extensions.
ax.text(2.4, 3.6, "Operators", ha="center", fontsize=23, color=TEAL)
chip(ax, 2.4, 2.95, "recurrence: renewal", TEAL, 4.1)
chip(ax, 2.4, 2.3, "convolution: delay", TEAL, 4.1)
ax.text(2.4, 1.55, "Extensions", ha="center", fontsize=23, color=SLATE)
for k, s in enumerate(["age groups", "regions", "finite population",
                       "changing delay"]):
    row, col = divmod(k, 2)
    chip(ax, 1.35 + col * 2.15, 0.95 - row * 0.62, s, SLATE, 2.05, h=0.5,
         size=15)

# One composed model, drawn as a small epidemic curve.
arrow(ax, (4.5, 2.0), (5.6, 2.0))
ax.text(5.05, 2.35, "compose", ha="center", fontsize=18, color=GREY)
ax.add_patch(FancyBboxPatch((5.8, 0.6), 3.6, 2.8,
                            boxstyle="round,pad=0,rounding_size=0.2",
                            facecolor="#e8f1f5", edgecolor=TEAL, lw=2.5))
ax.text(7.6, 3.05, "one model", ha="center", fontsize=23, color=TEAL)
t = np.linspace(0, 1, 60)
curve = np.exp(-((t - 0.45) / 0.18) ** 2)
ax.plot(6.2 + 2.8 * t, 0.95 + 1.6 * curve, color=TEAL, lw=3)
ax.bar(6.2 + 2.8 * t[::5], 1.3 * np.roll(curve, 6)[::5], width=0.16,
       bottom=0.95, color=BRICK, alpha=0.35)
ax.plot([6.1, 9.1], [0.95, 0.95], color=GREY, lw=1.2)

# Gradients on every backend, CPU and GPU.
arrow(ax, (9.6, 2.0), (10.7, 2.0))
ax.text(10.15, 2.35, "gradient", ha="center", fontsize=18, color=GREY)
ax.text(13.3, 3.6, "Every AD backend", ha="center", fontsize=23,
        color=BRICK)
for k, s in enumerate(["ForwardDiff", "ReverseDiff", "Enzyme",
                       "Mooncake"]):
    row, col = divmod(k, 2)
    chip(ax, 12.15 + col * 2.3, 2.95 - row * 0.65, s, BRICK, 2.1)
chip(ax, 12.15, 1.0, "CPU", INK, 2.1, h=0.6, size=21)
chip(ax, 14.45, 1.0, "GPU", INK, 2.1, h=0.6, size=21)

out = ROOT / "figures" / "recurrences-schematic.png"
fig.savefig(out, dpi=150, facecolor="white", bbox_inches="tight",
            pad_inches=0.05)
print(f"wrote {out}")
