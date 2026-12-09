"""One Snakemake workflow placed on three kinds of machine.

Run with: uv run --with matplotlib scripts/finetune-hosts.py
Facts from seabbs/bdbv-hub-modelling: workflow/rules/*.smk,
workflow/config.yaml (precision), workflow/README.md (cluster, M4 Max).
"""

from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch

TEAL = "#1f6f8b"
SLATE = "#4a5899"
BRICK = "#b5432f"
GREY = "#6b6b6b"
LIGHT = "#eef1f4"

OUT = Path(__file__).resolve().parent.parent / "figures"
OUT = OUT / "finetune-hosts.png"


def box(ax, x, y, w, h, colour, title, lines, fill=LIGHT):
    ax.add_patch(
        FancyBboxPatch(
            (x, y), w, h,
            boxstyle="round,pad=0.02,rounding_size=0.08",
            fc=fill, ec=colour, lw=2.5,
        )
    )
    ax.text(x + 0.15, y + h - 0.28, title, color=colour,
            fontsize=17, fontweight="bold", va="top")
    for i, line in enumerate(lines):
        ax.text(x + 0.15, y + h - 0.85 - 0.42 * i, line,
                color="#222222", fontsize=14, va="top")


def arrow(ax, start, end, colour):
    ax.add_patch(
        FancyArrowPatch(start, end, arrowstyle="-|>",
                        mutation_scale=22, color=colour, lw=2.2)
    )


fig, ax = plt.subplots(figsize=(12.6, 7.2))
ax.set_xlim(0, 12.6)
ax.set_ylim(0, 7.2)
ax.axis("off")

box(ax, 0.2, 1.6, 3.85, 4.0, GREY, "Snakemake workflow",
    ["simulate outbreaks", "fine-tune (LoRA)",
     "score checkpoints", "evaluate and paper",
     "91 rules"])

hosts = [
    (5.3, BRICK, "Laptop", ["Apple M4 Max (MPS)", "fp32"]),
    (3.15, TEAL, "Workstation (archie)",
     ["NVIDIA RTX 2070 (CUDA)", "fp16 mixed precision"]),
    (1.0, SLATE, "LSHTM cluster",
     ["Slurm, 2 x NVIDIA A40", "bf16 mixed precision"]),
]
for y, colour, title, lines in hosts:
    box(ax, 5.05, y, 3.95, 1.6, colour, title, lines)
    arrow(ax, (4.1, 3.6), (5.0, y + 0.8), colour)
    arrow(ax, (9.05, y + 0.8), (9.95, 3.6), colour)

box(ax, 10.0, 2.6, 2.4, 2.0, GREY, "Dashboard",
    ["loss", "scores", "nowcasts"])

ax.text(7.0, 0.45,
        "Same rules everywhere. Precision set from the GPU",
        ha="center", color=GREY, fontsize=13, style="italic")

fig.savefig(OUT, dpi=150, bbox_inches="tight", facecolor="white")
