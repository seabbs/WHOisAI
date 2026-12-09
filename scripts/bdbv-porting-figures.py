#!/usr/bin/env -S uv run --with matplotlib --script
"""Schematic for the BDBV hub porting slide.

Usage:
    ./scripts/bdbv-porting-figures.py

Writes figures/bdbv-porting-ports.png.
"""

import tempfile
import urllib.request
from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib import font_manager
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch

figs = Path(__file__).resolve().parent.parent / "figures"

teal, slate, brick = "#1f6f8b", "#4a5899", "#b5432f"
ink, muted, grey = "#1d2733", "#8a8f98", "#f4f2ec"
font = Path(tempfile.gettempdir()) / "Alata-Regular.ttf"
if not font.exists():
    urllib.request.urlretrieve(
        "https://raw.githubusercontent.com/google/fonts/main/ofl/alata/"
        "Alata-Regular.ttf", font)
font_manager.fontManager.addfont(str(font))
plt.rcParams.update({"font.size": 15,
                     "font.family": ["Alata", "DejaVu Sans"]})


def canvas(w, h):
    fig, ax = plt.subplots(figsize=(w / 10, h / 10), dpi=200)
    fig.subplots_adjust(0, 0, 1, 1)
    ax.set_xlim(0, w)
    ax.set_ylim(0, h)
    ax.set_aspect("equal")
    ax.axis("off")
    return fig, ax


def box(ax, x0, y0, x1, y1, edge, fill="white", lw=2):
    ax.add_patch(FancyBboxPatch(
        (x0, y0), x1 - x0, y1 - y0,
        boxstyle="round,pad=0,rounding_size=1.6",
        facecolor=fill, edgecolor=edge, linewidth=lw,
    ))


def text(ax, x, y, s, color=ink, **kw):
    ax.text(x, y, s, color=color, ha="center", va="center",
            linespacing=1.25, **kw)


def arrow(ax, x0, y0, x1, y1, color, lw=2.5):
    ax.add_patch(FancyArrowPatch(
        (x0, y0), (x1, y1), arrowstyle="-|>", mutation_scale=lw * 7,
        color=color, linewidth=lw,
    ))


def ports():
    fig, ax = canvas(110, 66)
    rows = [
        (teal, "BVDOutbreakSize", "Julia, Turing.jl",
         "Renewal model", "something like it,\nnot line by line"),
        (slate, "epinowcast delays", "R and Stan",
         "Reporting delays", "checked live against\nepinowcast in R"),
        (brick, "baselinenowcast", "R",
         "Baseline nowcast", "checked against\nR fixtures"),
    ]
    text(ax, 16, 62, "Where it came from", muted, fontsize=14)
    text(ax, 94, 62, "How we checked it", muted, fontsize=14)
    for i, (col, name, lang, _, check) in enumerate(rows):
        yc = 50 - i * 17
        box(ax, 1, yc - 6.5, 31, yc + 6.5, col, col)
        text(ax, 16, yc + 2.2, name, "white", fontsize=16,
             fontweight="normal")
        text(ax, 16, yc - 2.8, lang, "white", fontsize=14)
        arrow(ax, 32, yc, 40, yc, col)
        text(ax, 94, yc, check, muted, fontsize=13)
        ax.plot([71, 79], [yc, yc], color=muted, lw=1.5, ls=":")
    box(ax, 41, 3, 70, 59, teal, grey, lw=2.5)
    text(ax, 55.5, 61.5, "PyRenew (Python, JAX)", teal, fontsize=16,
         fontweight="normal")
    for i in range(3):
        yc = 50 - i * 17
        box(ax, 43.5, yc - 5, 67.5, yc + 5, muted)
        text(ax, 55.5, yc, rows[i][3], ink, fontsize=15)
    fig.savefig(figs / "bdbv-porting-ports.png", facecolor="white")


ports()
