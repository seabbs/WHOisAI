#!/usr/bin/env -S uv run --with matplotlib --script
"""Merged chronodist pull requests over the weekend it was built.

Usage:
    ./scripts/chronodist-weekend.py

Needs an authenticated gh. Counts pull requests opened by seabbs-bot and
leaves out the README render pull requests from GitHub Actions. Times are
UTC, which is UK time in December. Writes figures/chronodist-weekend.png.
"""

import json
import subprocess
from datetime import datetime, timedelta, timezone
from pathlib import Path

import matplotlib.dates as mdates
import matplotlib.pyplot as plt

root = Path(__file__).resolve().parent.parent
out = root / "figures" / "chronodist-weekend.png"
prs = json.loads(subprocess.run(
    ["gh", "pr", "list", "-R", "seabbs/chronodist", "--state", "merged",
     "--limit", "1000", "--json", "number,author,mergedAt"],
    capture_output=True, text=True, check=True,
).stdout)

utc = timezone.utc
start = datetime(2026, 12, 4, 16, tzinfo=utc)
end = datetime(2026, 12, 7, 0, tzinfo=utc)


def when(s):
    return datetime.fromisoformat(s.replace("Z", "+00:00"))


merged = sorted(
    (when(p["mergedAt"]), p["number"]) for p in prs
    if p["author"]["login"] == "seabbs-bot" and when(p["mergedAt"]) < end
)
times = [start] + [t for t, _ in merged]
counts = [0] + list(range(1, len(merged) + 1))
at = {n: (t, i + 1) for i, (t, n) in enumerate(merged)}

# The first commit (0b23963, 16:37 on Friday) already summed out the true
# dates, fitted through epidist and corrected for right truncation. The
# notes mark what came after it.
at[0] = (datetime(2026, 12, 4, 16, 37, tzinfo=utc), 0)
notes = [
    (0, "First model", (8, 62)),
    (25, "Compared with\nchronofix on Ebola", (-10, 112)),
    (74, "Speed measured\nagainst chronofix", (-10, 115)),
    (89, "Smooth prior on\nonset dates", (20, -30)),
    (183, "Real-time fits checked\nagainst final data", (15, -45)),
]

teal, slate, brick = "#1f6f8b", "#4a5899", "#b5432f"
ink, muted, band = "#333333", "#6b7280", "#f1f2f4"
plt.rcParams.update({"font.size": 15, "font.family": "DejaVu Sans"})
fig, ax = plt.subplots(figsize=(8, 4.4), dpi=200)

# Shade the nights, 22:00 to 07:00.
night = datetime(2026, 12, 4, 22, tzinfo=utc)
while night < end:
    ax.axvspan(night, min(night + timedelta(hours=9), end),
               color=band, zorder=0, linewidth=0)
    night += timedelta(days=1)

ax.step(times + [end], counts + [counts[-1]], where="post",
        color=slate, linewidth=2.5, zorder=2)
for n, label, offset in notes:
    t, y = at[n]
    ax.plot(t, y, "o", color=brick, markersize=7, zorder=3)
    ax.annotate(label, (t, y), xytext=offset, textcoords="offset points",
                fontsize=12, color=ink, va="center",
                arrowprops={"arrowstyle": "-", "color": muted, "lw": 1})

for day, name in [(4, "Fri"), (5, "Sat"), (6, "Sun")]:
    mid = datetime(2026, 12, day, 12, tzinfo=utc)
    ax.text(max(mid, start + timedelta(hours=3)), counts[-1] * 1.12, name,
            ha="center", color=muted, fontweight="bold")

ax.set_xlim(start, end)
ax.set_ylim(0, counts[-1] * 1.2)
ax.set_ylabel("Pull requests merged", color=ink)
ax.xaxis.set_major_locator(mdates.HourLocator(byhour=[0, 12]))
ax.xaxis.set_major_formatter(mdates.DateFormatter("%H:%M"))
ax.tick_params(colors=ink)
for side in ("top", "right"):
    ax.spines[side].set_visible(False)
fig.tight_layout()
fig.savefig(out, facecolor="white")
print(f"{len(merged)} merged, last at {merged[-1][0]:%a %H:%M}")
