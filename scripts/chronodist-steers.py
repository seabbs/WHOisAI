#!/usr/bin/env -S uv run --with matplotlib --script
"""Speed-up after each of Sam's steers on chronodist.

Usage:
    ./scripts/chronodist-steers.py

The numbers are copied from the seabbs/chronodist pull requests and issues
named on each row. All are the Ebola benchmark, 500 cases, max_delay = 60.
Most are milliseconds per gradient; the root curve row is seconds per fit.
Writes figures/chronodist-steers.png.
"""

from pathlib import Path

import matplotlib.pyplot as plt

root = Path(__file__).resolve().parent.parent
out = root / "figures" / "chronodist-steers.png"

# (steer, where, before, after, unit, adopted)
steers = [
    ("Sum in closed form,\nnot day by day", "#46 → #64",
     35.1, 2.49, "ms", True),
    ("Build lookups once,\nas epidist does", "#46 → #98",
     2.2, 1.8, "ms", True),
    ("Build each delay once\nand look it up", "#46 → #159",
     36.6, 19.9, "ms", True),
    ("Don't repeat work\nthat does not change", "#162 → #225",
     10.26, 7.99, "ms", True),
    ("Use primarycensored's\nC++ functions", "#143",
     6.91, 6.19, "ms", False),
    ("Question the slow\ndefault prior", "#244 → #245",
     316, 84, "s", True),
]

teal, slate, brick = "#1f6f8b", "#4a5899", "#b5432f"
ink, muted, grid = "#333333", "#6b7280", "#e5e7eb"
plt.rcParams.update({"font.size": 15, "font.family": "DejaVu Sans"})
fig, ax = plt.subplots(figsize=(8, 5.2), dpi=300)

ys = list(range(len(steers)))[::-1]
for y, (label, where, before, after, unit, adopted) in zip(ys, steers):
    factor = before / after
    colour = teal if adopted else brick
    ax.barh(y, factor, height=0.62, color=colour, zorder=2)
    unit_text = "ms per gradient" if unit == "ms" else "s per fit"
    note = f"{before:g} → {after:.3g} {unit_text}"
    if not adopted:
        note += ", not adopted"
    ax.text(factor * 1.06, y, f"{factor:.1f}×", va="center",
            ha="left", color=ink, fontsize=15, fontweight="bold")
    ax.text(1.02, y - 0.43, f"{where}   {note}", va="center",
            ha="left", color=muted, fontsize=10.5)

ax.set_yticks(ys, [s[0] for s in steers], fontsize=13, color=ink)
ax.set_xscale("log")
ax.set_xlim(1, 40)
ax.set_xticks([1, 2, 5, 10, 20], ["1×", "2×", "5×", "10×", "20×"])
ax.set_xlabel("Times faster after the change", color=ink)
ax.set_ylim(-0.75, len(steers) - 0.4)
ax.grid(axis="x", color=grid, zorder=0)
for side in ("top", "right", "left"):
    ax.spines[side].set_visible(False)
ax.tick_params(axis="y", length=0)
ax.tick_params(colors=ink)

fig.tight_layout()
fig.savefig(out, facecolor="white")
print(f"wrote {out}")
