#!/usr/bin/env -S uv run --with matplotlib --script
"""Schematics for the BDBV hub porting slides.

Shares its style with scripts/agents-time.py.

Usage:
    ./scripts/bdbv-porting-figures.py

Writes figures/bdbv-porting-ports.png, figures/bdbv-porting-timeline.png
and figures/bdbv-porting-chain.png.
Dates are from the git log of seabbs/bdbv-hub-modelling and the commit
history of InsightNet-US/BDBV-Modeling-Hub, read 6 December 2026.
"""

from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch

figs = Path(__file__).resolve().parent.parent / "figures"

teal, slate, brick = "#1f6f8b", "#4a5899", "#b5432f"
ink, muted, grey = "#333333", "#6b7280", "#f3f4f6"
plt.rcParams.update({"font.size": 15, "font.family": "DejaVu Sans"})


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
             fontweight="bold")
        text(ax, 16, yc - 2.8, lang, "white", fontsize=14)
        arrow(ax, 32, yc, 40, yc, col)
        text(ax, 94, yc, check, muted, fontsize=13)
        ax.plot([71, 79], [yc, yc], color=muted, lw=1.5, ls=":")
    box(ax, 41, 3, 70, 59, teal, grey, lw=2.5)
    text(ax, 55.5, 61.5, "PyRenew (Python, JAX)", teal, fontsize=16,
         fontweight="bold")
    for i in range(3):
        yc = 50 - i * 17
        box(ax, 43.5, yc - 5, 67.5, yc + 5, muted)
        text(ax, 55.5, yc, rows[i][3], ink, fontsize=15)
    fig.savefig(figs / "bdbv-porting-ports.png", facecolor="white")


def timeline():
    fig, ax = canvas(110, 44)
    events = [
        (19, "Oct", "Hub opens a\nnowcasting round", muted, True),
        (26, "Oct", "We ask the hub\nabout imputation", muted, False),
        (27, "Oct", "First commit,\nPyRenew model", teal, True),
        (28, "Oct", "epinowcast delays,\nbaselinenowcast port", slate,
         False),
        (2, "Nov", "baselinenowcast\nin JAX", brick, True),
        (3, "Nov", "First two\nsubmissions", teal, False),
    ]
    x0, x1 = 12, 98
    ax.plot([4, 106], [22, 22], color=ink, lw=2)
    for i, (day, month, label, col, up) in enumerate(events):
        # Evenly spaced, so the labels fit; the dates carry the timing.
        x = x0 + (x1 - x0) * i / (len(events) - 1)
        ax.plot(x, 22, "o", ms=13, color=col, mec="white", mew=2)
        sign = 1 if up else -1
        ax.plot([x, x], [22 + sign * 2, 22 + sign * 6], color=col, lw=1.5)
        text(ax, x, 22 + sign * 4.2 - sign * 6.5, f"{day} {month}", col,
             fontsize=13, fontweight="bold")
        text(ax, x, 22 + sign * 11.5, label, ink, fontsize=14)
    fig.savefig(figs / "bdbv-porting-timeline.png", facecolor="white")


def chain():
    fig, ax = canvas(110, 66)
    models = [
        ("Renewal model informed by BVDOutbreakSize", teal),
        ("Renewal model, each province on its own", teal),
        ("Renewal model of health zones", teal),
        ("Random walk from a baseline nowcast", brick),
        ("Random walk", muted),
    ]
    text(ax, 30, 63, "Candidates, most to least complex", muted,
         fontsize=14)
    for i, (label, col) in enumerate(models):
        yc = 54 - i * 11.5
        box(ax, 1, yc - 4.2, 59, yc + 4.2, col, col)
        text(ax, 30, yc, label, "white", fontsize=14, fontweight="bold")
        arrow(ax, 60, yc, 69, yc, col)
        if i < len(models) - 1:
            arrow(ax, 30, yc - 4.4, 30, yc - 7.1, muted, lw=1.8)
            text(ax, 39, yc - 5.75, "fails", muted, fontsize=12)
    box(ax, 70, 4, 92, 60, slate, grey, lw=2.5)
    text(ax, 81, 46, "Checks", slate, fontsize=15, fontweight="bold")
    text(ax, 81, 34, "Hub format\n\nFit\nconverged", slate, fontsize=13)
    text(ax, 81, 16,
         "Plausibility\nonly warns.\nI read it in\nthe pull\nrequest",
         muted, fontsize=12)
    arrow(ax, 93, 32, 99, 32, slate)
    text(ax, 104, 32, "First\nto pass\nis\nsubmitted", ink,
         fontsize=13, fontweight="bold")
    fig.savefig(figs / "bdbv-porting-chain.png", facecolor="white")


ports()
timeline()
chain()
