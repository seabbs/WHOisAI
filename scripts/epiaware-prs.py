#!/usr/bin/env -S uv run --with matplotlib --script
"""Merged pull requests across the EpiAware org, by author.

Counts from the GitHub search API, read 6 December 2026, with queries of
the form `org:EpiAware is:pr is:merged author:<login>`. 2,402 in all.

Usage:
    ./scripts/epiaware-prs.py

Writes figures/epiaware-prs.png.
"""

from pathlib import Path

import matplotlib.pyplot as plt

out = Path(__file__).resolve().parent.parent / "figures" / "epiaware-prs.png"

teal, slate, ink, muted = "#1f6f8b", "#4a5899", "#333333", "#9ca3af"
rows = [
    ("seabbs-bot (my agents)", 1736, teal),
    ("Dependabot", 295, muted),
    ("seabbs (me)", 222, slate),
    ("sbfnk-bot (Seb's agents)", 56, teal),
    ("GitHub Actions", 54, muted),
    ("Others", 25, muted),
    ("sbfnk (Seb)", 14, slate),
]
plt.rcParams.update({"font.size": 15, "font.family": "DejaVu Sans"})
fig, ax = plt.subplots(figsize=(9, 5.2), dpi=200)
labels = [r[0] for r in rows][::-1]
values = [r[1] for r in rows][::-1]
colours = [r[2] for r in rows][::-1]
ax.barh(labels, values, color=colours, height=0.7)
for y, v in enumerate(values):
    ax.text(v + 25, y, f"{v:,}", va="center", color=ink)
ax.set_xlim(0, 2000)
ax.set_xlabel("Merged pull requests, Sept 2024 to Dec 2026", color=ink)
for side in ("top", "right", "left"):
    ax.spines[side].set_visible(False)
ax.tick_params(axis="y", length=0)
fig.tight_layout()
fig.savefig(out, facecolor="white")
print(out)
