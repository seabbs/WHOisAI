#!/usr/bin/env -S uv run --with matplotlib --with numpy --with scipy --script
"""Draw what chronofix does: fix a line list's dates and estimate delays."""
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import FancyArrowPatch
from scipy.stats import gamma

BLUE, GREEN, RED, GREY = "#5DA5DA", "#2E8B57", "#E07A5F", "#6B7280"
plt.rcParams.update({"font.size": 15, "font.family": "sans-serif"})

fig, (ax, bx) = plt.subplots(
    1, 2, figsize=(13, 3.4), gridspec_kw={"width_ratios": [1.6, 1]}
)

# Left: a line list, one person per row: onset then hospital admission.
rows = [
    (2, 7, None),  # fine
    (4, 9, "wrong"),  # admission recorded wrongly
    (1, 5, None),
    (5, None, "missing"),  # admission missing
]
for i, (on, hosp, kind) in enumerate(rows):
    y = len(rows) - i
    if kind == "wrong":
        ax.plot([on, hosp], [y, y], color=BLUE, lw=3, zorder=1)
        ax.scatter([on, hosp], [y, y], s=140, color="white",
                   edgecolor=BLUE, lw=3, zorder=2)
        ax.scatter([17], [y], s=160, marker="x", color=RED, lw=3)
        ax.add_patch(FancyArrowPatch(
            (16.6, y + 0.15), (hosp + 0.4, y + 0.15),
            connectionstyle="arc3,rad=0.35", arrowstyle="-|>",
            mutation_scale=18, color=RED, lw=2))
        ax.text(17.5, y, "wrong date", va="center", color=RED)
    elif kind == "missing":
        ax.plot([on, on + 4.5], [y, y], color=BLUE, lw=3, ls=":",
                zorder=1)
        ax.scatter([on], [y], s=140, color="white", edgecolor=BLUE,
                   lw=3, zorder=2)
        ax.scatter([on + 4.5], [y], s=140, color="white",
                   edgecolor=GREEN, lw=3, ls="--", zorder=2)
        ax.text(17.5, y, "missing date", va="center", color=GREEN)
    else:
        ax.plot([on, hosp], [y, y], color=BLUE, lw=3, zorder=1)
        ax.scatter([on, hosp], [y, y], s=140, color="white",
                   edgecolor=BLUE, lw=3, zorder=2)
ax.text(0, 5.0, "Line list: onset to hospital admission",
        fontweight="bold", color="#333")
ax.set_xlim(-0.5, 24)
ax.set_ylim(0.4, 5.5)
ax.axis("off")

# Right: the estimated delay with uncertainty.
x = np.linspace(0, 14, 300)
for shape, scale in [(2.6, 1.7), (3.2, 1.4), (2.9, 1.55), (2.4, 1.9)]:
    bx.plot(x, gamma.pdf(x, shape, scale=scale), color=BLUE, alpha=0.35,
            lw=1.5)
bx.plot(x, gamma.pdf(x, 2.8, scale=1.6), color=BLUE, lw=3)
bx.set_title("Estimated delay", fontweight="bold", color="#333",
             loc="left", fontsize=15)
bx.set_xlabel("Days from onset to admission")
bx.set_yticks([])
for s in ["top", "right", "left"]:
    bx.spines[s].set_visible(False)

fig.tight_layout()
fig.savefig("figures/chronofix-what.png", dpi=250)
