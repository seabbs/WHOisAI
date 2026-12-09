#!/usr/bin/env -S uv run --with matplotlib --script
"""ComposableRecurrences work over a train trip from Sapporo to Nagasaki.

A map of Japan with the main rail corridor from Sapporo to Nagasaki, and
an inset of merged pull requests per day in Japan time (UTC+9), from
30 September to 28 October 2026. Days on which a cloud agent session
(claude.ai/code, commits authored "Claude") pushed commits are teal.

Counts from `gh pr list -R EpiAware/ComposableRecurrences.jl --state all
--json mergedAt` and `git log --author=Claude`, read 6 December 2026.
The route is the main Shinkansen corridor, not the stops actually taken.
Coastlines are Natural Earth 1:50m admin 0 countries (public domain).

Usage:
    ./scripts/recurrences-japan.py

Writes figures/recurrences-japan.png.
"""

import json
import tempfile
import urllib.request
from datetime import date
from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.patches import Polygon

root = Path(__file__).resolve().parent.parent
out = root / "figures" / "recurrences-japan.png"
url = (
    "https://raw.githubusercontent.com/nvkelso/natural-earth-vector/"
    "master/geojson/ne_50m_admin_0_countries.geojson"
)
cache = Path(tempfile.gettempdir()) / "ne_50m_admin_0_countries.geojson"
if not cache.exists():
    urllib.request.urlretrieve(url, cache)
countries = json.loads(cache.read_text())["features"]

teal, slate, brick = "#1f6f8b", "#4a5899", "#b5432f"
ink, muted, land, other = "#333333", "#9ca3af", "#e5e7eb", "#f3f4f6"

# (JST day, merged pull requests, commits from cloud agent sessions)
days = [
    ("2026-09-30", 4, 0), ("2026-10-01", 34, 0), ("2026-10-02", 0, 0),
    ("2026-10-03", 0, 0), ("2026-10-04", 6, 44), ("2026-10-05", 5, 18),
    ("2026-10-06", 5, 24), ("2026-10-07", 20, 62), ("2026-10-08", 6, 78),
    ("2026-10-09", 7, 99), ("2026-10-10", 0, 0), ("2026-10-11", 0, 0),
    ("2026-10-12", 13, 84), ("2026-10-13", 22, 77), ("2026-10-14", 16, 95),
    ("2026-10-15", 18, 109), ("2026-10-16", 7, 78), ("2026-10-17", 0, 0),
    ("2026-10-18", 0, 0), ("2026-10-19", 5, 25), ("2026-10-20", 12, 70),
    ("2026-10-21", 13, 45), ("2026-10-22", 2, 21), ("2026-10-23", 5, 28),
    ("2026-10-24", 0, 0), ("2026-10-25", 0, 0), ("2026-10-26", 3, 5),
    ("2026-10-27", 18, 0), ("2026-10-28", 12, 0),
]

# Main rail corridor, (lon, lat): Sapporo, Shin-Hakodate-Hokuto, Sendai,
# Tokyo, Nagoya, Shin-Osaka, Hiroshima, Hakata, Nagasaki.
route = [
    (141.35, 43.07), (140.65, 41.90), (140.88, 38.26), (139.77, 35.68),
    (136.88, 35.17), (135.50, 34.73), (132.48, 34.40), (130.42, 33.59),
    (129.87, 32.75),
]

plt.rcParams.update({"font.size": 15, "font.family": "DejaVu Sans"})
fig = plt.figure(figsize=(12, 10), dpi=200)
ax = fig.add_axes([0, 0, 1, 1])
ax.set_facecolor("white")


def rings(geometry):
    if geometry["type"] == "Polygon":
        return [geometry["coordinates"][0]]
    return [poly[0] for poly in geometry["coordinates"]]


for feature in countries:
    japan = feature["properties"]["ADM0_A3"] == "JPN"
    for ring in rings(feature["geometry"]):
        ax.add_patch(Polygon(
            ring, closed=True, facecolor=land if japan else other,
            edgecolor=muted if japan else "#d1d5db",
            linewidth=0.8, zorder=1,
        ))

lons, lats = zip(*route)
ax.plot(lons, lats, color=brick, linewidth=3.5, linestyle=(0, (4, 2)),
        solid_capstyle="round", zorder=3)
for (lon, lat), name, dx, ha in [
    (route[0], "Sapporo", 0.35, "left"),
    (route[-1], "Nagasaki", -0.35, "right"),
]:
    ax.plot(lon, lat, "o", color=brick, markersize=13, zorder=4,
            markeredgecolor="white", markeredgewidth=2)
    ax.text(lon + dx, lat, name, ha=ha, va="center", fontsize=22,
            color=ink, fontweight="bold", zorder=5)

ax.set_xlim(124.6, 151.0)
ax.set_ylim(29.8, 47.4)
ax.set_aspect(1 / 0.8)  # roughly equal distances at 37 degrees north
ax.axis("off")

# Inset: merged pull requests per day.
inset = fig.add_axes([0.62, 0.05, 0.36, 0.24])
xs = range(len(days))
inset.bar(
    xs, [d[1] for d in days], width=0.8,
    color=[teal if d[2] > 0 else muted for d in days],
)
ticks = [i for i, d in enumerate(days) if d[0][-2:] in ("01", "15")]
inset.set_xticks(
    ticks,
    [date.fromisoformat(days[i][0]).strftime("%-d %b") for i in ticks],
)
inset.set_title(
    "Changes merged each day, Japan time", loc="left", color=ink,
    fontsize=16,
)
inset.text(
    0.98, 0.95, "teal: agents in the cloud",
    transform=inset.transAxes, ha="right", va="top", color=teal,
    fontsize=14,
)
inset.set_facecolor("white")
for side in ("top", "right"):
    inset.spines[side].set_visible(False)
inset.tick_params(colors=ink)

fig.savefig(out, facecolor="white")
print(out)
