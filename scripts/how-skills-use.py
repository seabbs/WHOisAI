#!/usr/bin/env -S uv run --with matplotlib --script
"""Bar chart of how often agents loaded my eight most used skills.

Counts are Skill tool calls in the Claude Code session logs on my laptop
(~/.claude/projects/**/*.jsonl, subagent logs included), 20 July to
6 December 2026, read on 6 December 2026. Only skills from seabbs/skills
and my dotfiles are counted, 614 calls in all.

Usage:
    ./scripts/how-skills-use.py

Writes figures/how-skills-use.png, 2400 px wide.
"""

import tempfile
import urllib.request
from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib import font_manager

out = Path(__file__).resolve().parent.parent / "figures" / "how-skills-use.png"

teal, slate, brick = "#1f6f8b", "#4a5899", "#b5432f"
ink, muted = "#1d2733", "#8a8f98"

counts = [
    ("pre-pr-checks", 100, slate),
    ("r-development", 97, teal),
    ("stan-development", 75, teal),
    ("julia-development", 66, teal),
    ("pr-automate", 61, slate),
    ("lint", 52, slate),
    ("test", 47, slate),
    ("commit", 41, slate),
]

font = Path(tempfile.gettempdir()) / "Alata-Regular.ttf"
if not font.exists():
    urllib.request.urlretrieve(
        "https://raw.githubusercontent.com/google/fonts/main/ofl/alata/"
        "Alata-Regular.ttf", font)
font_manager.fontManager.addfont(str(font))
plt.rcParams.update({"font.size": 17,
                     "font.family": ["Alata", "DejaVu Sans"]})
fig, ax = plt.subplots(figsize=(12, 6), dpi=200)
names = [n for n, _, _ in counts][::-1]
values = [v for _, v, _ in counts][::-1]
colours = [c for _, _, c in counts][::-1]
bars = ax.barh(names, values, color=colours, height=0.7)
for bar, v in zip(bars, values):
    ax.text(v + 1.5, bar.get_y() + bar.get_height() / 2, str(v),
            va="center", color=ink, fontsize=16)
for side in ("top", "right", "bottom"):
    ax.spines[side].set_visible(False)
ax.spines["left"].set_color(muted)
ax.set_xticks([])
ax.tick_params(axis="y", length=0, labelcolor=ink)
ax.set_xlim(0, 112)
ax.text(1.0, 0.16, "614 skill loads in all,\n20 July to 6 December 2026",
        transform=ax.transAxes, ha="right", va="bottom", color=ink,
        fontsize=18)
ax.text(1.0, 0.02, "teal: a language guide   slate: a workflow step",
        transform=ax.transAxes, ha="right", va="bottom", color=muted,
        fontsize=14)
fig.tight_layout()
fig.savefig(out, facecolor="white")
