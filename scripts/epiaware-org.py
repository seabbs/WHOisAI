#!/usr/bin/env -S uv run --with matplotlib --with pillow --script
"""Schematic of the EpiAware org: one kit feeding the packages that adopt it.

Each change to a package then runs the twilight factory loop, cut from
figures/workflows-loops.png, so run scripts/workflows-loops.py first.

The ten packages are those whose test/Project.toml lists the kit.

Usage:
    ./scripts/epiaware-org.py

Writes figures/epiaware-org.png.
"""

import tempfile
import urllib.request
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from matplotlib import font_manager
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
out = ROOT / "figures" / "epiaware-org.png"

teal, slate, brick = "#1f6f8b", "#4a5899", "#b5432f"
ink, muted, light, pale = "#1d2733", "#8a8f98", "#e8f1f5", "#eef0f7"
font = Path(tempfile.gettempdir()) / "Alata-Regular.ttf"
if not font.exists():
    urllib.request.urlretrieve(
        "https://raw.githubusercontent.com/google/fonts/main/ofl/alata/"
        "Alata-Regular.ttf", font)
font_manager.fontManager.addfont(str(font))
plt.rcParams.update({"font.size": 15,
                     "font.family": ["Alata", "DejaVu Sans"]})
fig, ax = plt.subplots(figsize=(11, 9.2), dpi=200)
fig.subplots_adjust(0, 0, 1, 1)
ax.set_xlim(0, 110)
ax.set_ylim(-30, 70)
ax.set_autoscale_on(False)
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
            linespacing=1.05, **kw)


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
     fontweight="normal")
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
         fontweight="normal")
pyb = py1 - 5 * (ph + gap) + gap

# Kit to packages.
arrow((kx1 + 0.5, 50), (px0 - 1, 50), teal, 4)
text((kx1 + px0) / 2, 56, "scaffold once", teal, fontsize=13)
arrow((kx1 + 0.5, 36), (px0 - 1, 36), teal, 4)
text((kx1 + px0) / 2, 42, "weekly sync\nopens a PR", teal, fontsize=13)
arrow((px0 - 1, 24), (kx1 + 0.5, 24), muted, 2.5)
text((kx1 + px0) / 2, 28.5, "fixes go back\ninto the kit", muted,
     fontsize=13)

# Each change runs the twilight factory loop.
loops = Image.open(ROOT / "figures" / "workflows-loops.png")
w, h = loops.size
x0, x1 = int(w * 7.8 / 23.2), int(w * 15.4 / 23.2)
twilight = np.array(loops.convert("RGB").crop((x0, 0, x1, h)))
# Blank the dark factory's steer, which sits above the twilight PR card.
cut = int(w * 14.75 / 23.2) - x0
twilight[: int(h * (1 - 4.9 / 8.6)), cut:] = 255
ly0, ly1 = -30, 19
lx1 = 108
lx0 = lx1 - (ly1 - ly0) * twilight.shape[1] / twilight.shape[0]
ax.imshow(twilight, extent=(lx0, lx1, ly0, ly1), zorder=1)
arrow((px0 + 4, pyb - 0.5), (lx0 + 5, -2), slate, 3, rad=0.3)
text(kc + 6, 2, "on each change", slate,
     fontsize=15)

fig.savefig(out, facecolor="white")
print(out)
