#!/usr/bin/env -S uv run --with matplotlib --with pillow --script
"""Title slide banner: Sam steers bots, held in by docs, a workflow and a target.

Usage:
    ./scripts/whoisai-title.py

Sam, with his issues, talks to seabbs-bot, and seabbs-review-bot ticks off
the work. The bot hands work to a crowd of agents that run between two
rails, independent infrastructure labelled docs, workflow, tests and
targets. The crowd feeds the talk's four examples, each arrow coloured by
how the project is run: teal for a person in the loop, slate for a
twilight factory and brick for a dark factory. Text is set in Alata, the
heading font of samabbott.co.uk, fetched from Google Fonts.
Coastlines are Natural Earth 1:50m admin 0 countries (public domain).
Writes figures/whoisai-title.png at 2000 by 484 pixels.
"""

import json
import tempfile
import urllib.request
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch, Polygon
from PIL import Image, ImageDraw

TEAL = "#1f6f8b"
SLATE = "#4a5899"
BRICK = "#b5432f"
GREY = "#8a8f98"
INK = "#1d2733"
LINE = "#e4e1d8"


def use_alata():
    """Fetch Alata once and make it the default font."""
    from matplotlib import font_manager
    url = ("https://raw.githubusercontent.com/google/fonts/main/ofl/alata/"
           "Alata-Regular.ttf")
    path = Path(tempfile.gettempdir()) / "Alata-Regular.ttf"
    if not path.exists():
        urllib.request.urlretrieve(url, path)
    font_manager.fontManager.addfont(str(path))
    plt.rcParams["font.family"] = "Alata"


use_alata()
BOTS = ["seabbs-bot.jpg", "seabbs-review-bot.jpg"]
W, H = 16, 3.872  # axes units, matching the 2000 by 484 pixel image


def avatar(ax, path, x, y, size, ring, alpha=1.0):
    """Draw a round avatar with a coloured ring centred on (x, y)."""
    im = Image.open(f"figures/{path}").convert("RGBA").resize((300, 300))
    mask = Image.new("L", im.size, 0)
    ImageDraw.Draw(mask).ellipse((0, 0, 299, 299), fill=int(255 * alpha))
    im.putalpha(mask)
    ax.add_patch(plt.Circle((x, y), size / 2 * 1.09, color=ring, zorder=4,
                            alpha=alpha))
    ax.imshow(np.asarray(im), extent=(x - size / 2, x + size / 2,
                                      y - size / 2, y + size / 2),
              zorder=5, aspect="auto")


def bubble(ax, x, y, colour, tail, w=0.85, h=0.42):
    """A chat bubble with three dots, its tail pointing to (tail)."""
    ax.add_patch(FancyBboxPatch((x - w / 2, y - h / 2), w, h,
                                boxstyle="round,pad=0.02,rounding_size=0.18",
                                facecolor="white", edgecolor=colour, lw=2.2,
                                zorder=6))
    tx = x + np.sign(tail[0] - x) * 0.12
    ax.add_patch(Polygon([(tx - 0.09, y - h / 2 + 0.01),
                          (tx + 0.09, y - h / 2 + 0.01), tail],
                         closed=True, facecolor="white", edgecolor=colour,
                         lw=2.2, zorder=5))
    for dx in (-0.2, 0, 0.2):
        ax.add_patch(plt.Circle((x + dx, y), 0.055, color=colour, zorder=7))


def box(ax, x, y, w, h, text, colour, size=11, fill="white"):
    """A rounded box centred on (x, y) with a short label."""
    ax.add_patch(FancyBboxPatch((x - w / 2, y - h / 2), w, h,
                                boxstyle="round,pad=0.02,rounding_size=0.08",
                                facecolor=fill, edgecolor=colour, lw=2,
                                zorder=3))
    ax.text(x, y, text, ha="center", va="center", fontsize=size,
            color=colour, fontweight="normal", zorder=4)


def arrow(ax, p, q, colour=TEAL, rad=0.0, scale=12, lw=1.8):
    ax.add_patch(FancyArrowPatch(p, q, arrowstyle="-|>",
                                 mutation_scale=scale, color=colour, lw=lw,
                                 zorder=2,
                                 connectionstyle=f"arc3,rad={rad}"))


def label(ax, x, text):
    ax.text(x, 0.18, text, ha="center", va="center", fontsize=12,
            color=INK, fontweight="normal")


def outbreak(ax, cx):
    """Reported cases as bars, then a projected outbreak with a fan."""
    t = np.arange(14)
    inc = 9 * np.exp(-((t - 8.5) / 3.6) ** 2) + 0.6
    obs = np.round(inc[:9] * np.random.default_rng(4).uniform(0.7, 1.2, 9))
    sx, sy = 0.15, 1.1 / inc.max()
    x0, y0 = cx - 1.05, 0.35
    ax.bar(x0 + t[:9] * sx + sx / 2, obs * sy, width=sx * 0.8, bottom=y0,
           color=GREY, alpha=0.55, zorder=2)
    tf = np.linspace(8, 13.5, 60)
    mid = 9 * np.exp(-((tf - 8.5) / 3.6) ** 2) + 0.6
    spread = (tf - 8) * 0.55
    ax.fill_between(x0 + tf * sx + sx / 2, y0 + (mid - spread).clip(0) * sy,
                    y0 + (mid + spread) * sy, color=BRICK, alpha=0.2, lw=0,
                    zorder=2)
    ax.plot(x0 + tf * sx + sx / 2, y0 + mid * sy, color=BRICK, lw=2.6,
            zorder=3)
    ax.plot([x0 - 0.05, x0 + 2.15], [y0, y0], color=GREY, lw=1.5)


def porting(ax, cx):
    """Julia, Stan and R models flowing into one Python model."""
    for k, name in enumerate(["Julia", "Stan", "R"]):
        y = 1.5 - k * 0.47
        box(ax, cx - 0.65, y, 0.72, 0.34, name, SLATE)
        arrow(ax, (cx - 0.26, y), (cx + 0.2, 0.94), TEAL)
    box(ax, cx + 0.72, 0.94, 0.98, 0.42, "Python", TEAL, size=12)


def finetune(ax, cx):
    """A reporting triangle feeding a small transformer block."""
    s = 0.19
    x0, y0 = cx - 1.05, 0.38
    for i in range(6):
        for j in range(6 - i):
            ax.add_patch(plt.Rectangle((x0 + j * s, y0 + i * s), s * 0.86,
                                       s * 0.86, color=TEAL,
                                       alpha=0.25 + 0.1 * j, lw=0))
    arrow(ax, (cx + 0.1, 0.95), (cx + 0.42, 0.95), TEAL)
    bx = cx + 0.75
    ax.add_patch(FancyBboxPatch((bx - 0.3, 0.38), 0.6, 1.14,
                                boxstyle="round,pad=0.02,rounding_size=0.08",
                                facecolor="white", edgecolor=SLATE, lw=2,
                                zorder=3))
    for k in range(3):
        ax.add_patch(plt.Rectangle((bx - 0.2, 0.5 + k * 0.34), 0.4, 0.22,
                                   color=SLATE, alpha=0.35 + 0.2 * k,
                                   lw=0, zorder=4))


def japan(ax, cx):
    """A small outline of Japan with a dashed route, Sapporo to Nagasaki."""
    url = ("https://raw.githubusercontent.com/nvkelso/natural-earth-vector/"
           "master/geojson/ne_50m_admin_0_countries.geojson")
    cache = Path(tempfile.gettempdir()) / "ne_50m_admin_0_countries.geojson"
    if not cache.exists():
        urllib.request.urlretrieve(url, cache)
    feats = json.loads(cache.read_text())["features"]
    geom = next(f["geometry"] for f in feats
                if f["properties"]["ADM0_A3"] == "JPN")
    polys = ([geom["coordinates"]] if geom["type"] == "Polygon"
             else geom["coordinates"])
    lon0, lat0, k = 137.5, 38.6, 0.105
    xy = lambda lon, lat: (cx + (lon - lon0) * k * 0.8,  # noqa: E731
                           1.02 + (lat - lat0) * k)
    for poly in polys:
        ring = np.array(poly[0])
        if not (129 < ring[:, 0].mean() < 146 and ring[:, 1].mean() > 30.5):
            continue
        if len(ring) < 20:
            continue
        ax.add_patch(Polygon([xy(*p) for p in ring], closed=True,
                             facecolor="#e5e7eb", edgecolor=GREY, lw=1,
                             zorder=2))
    route = [(141.35, 43.07), (140.65, 41.90), (140.88, 38.26),
             (139.77, 35.68), (136.88, 35.17), (135.50, 34.73),
             (132.48, 34.40), (130.42, 33.59), (129.87, 32.75)]
    pts = np.array([xy(*p) for p in route])
    ax.plot(*pts.T, color=BRICK, lw=2.2, ls=(0, (3, 1.6)), zorder=3)
    for p in (pts[0], pts[-1]):
        ax.plot(*p, "o", color=BRICK, ms=7, mec="white", mew=1.5, zorder=4)


fig = plt.figure(figsize=(12.5, 3.025))
ax = fig.add_axes([0, 0, 1, 1])
ax.set_xlim(0, W)
ax.set_ylim(0, H)
ax.set_aspect("equal")
ax.axis("off")

# Sam, with his issues, talks to seabbs-bot; the review bot ticks it off.
avatar(ax, "sam.jpg", 0.9, 0.95, 1.3, BRICK)
for k in range(3):
    d = 0.07 * (2 - k)
    ax.add_patch(FancyBboxPatch((0.25 + d, 2.25 + d), 0.95, 0.5,
                                boxstyle="round,pad=0.02,rounding_size=0.08",
                                facecolor="white", edgecolor=TEAL, lw=2,
                                zorder=3 + k))
ax.text(0.72, 2.5, "issues", ha="center", va="center", fontsize=12,
        color=TEAL, zorder=7)
ax.plot([0.9, 0.9], [1.65, 2.22], color=GREY, lw=1.6, ls="--", zorder=1)
avatar(ax, "seabbs-bot.jpg", 3.0, 1.05, 1.1, SLATE)
bubble(ax, 1.95, 2.0, BRICK, (1.45, 1.55))
bubble(ax, 3.0, 2.3, SLATE, (3.0, 1.7))
avatar(ax, "seabbs-review-bot.jpg", 4.05, 0.45, 0.62, SLATE)
ax.add_patch(plt.Circle((4.33, 0.69), 0.13, color=TEAL, zorder=8))
ax.text(4.33, 0.685, "✓", ha="center", va="center", fontsize=10,
        color="white", fontfamily="DejaVu Sans", zorder=9)

# Two rails of independent infrastructure channel the agents.
for y in (2.42, 3.62):
    ax.plot([4.55, 15.8], [y, y], color=LINE, lw=5, solid_capstyle="round",
            zorder=0)
for x, y, name, colour in [(6.42, 3.62, "docs", TEAL),
                           (9.45, 3.62, "workflow", SLATE),
                           (7.17, 2.42, "tests", TEAL),
                           (13.23, 2.42, "targets", BRICK)]:
    box(ax, x, y, 1.05, 0.32, name, colour, size=11, fill="white")

# The crowd of agents, talking to each other above the projects.
rng = np.random.default_rng(3)
pts = []
for i, x in enumerate(np.linspace(4.9, 15.5, 15)):
    y = 3.22 if i % 2 else 2.82
    pts.append((x + rng.uniform(-0.04, 0.04), y + rng.uniform(-0.04, 0.04)))
pts = np.array(pts)
for i in range(len(pts)):
    for j in range(i + 1, min(i + 3, len(pts))):
        ax.plot(*pts[[i, j]].T, color=SLATE, lw=1.2, alpha=0.45, zorder=1)
for i, (x, y) in enumerate(pts):
    avatar(ax, BOTS[(i + i // 2) % 2], x, y, 0.46, SLATE, alpha=0.9)
for i in (2, 7, 11):
    mx, my = pts[i:i + 2].mean(axis=0)
    ax.add_patch(FancyBboxPatch((mx - 0.17, my - 0.08), 0.34, 0.16,
                                boxstyle="round,pad=0.01,rounding_size=0.08",
                                facecolor="white", edgecolor=SLATE, lw=1.2,
                                zorder=6))
    for dx in (-0.08, 0, 0.08):
        ax.add_patch(plt.Circle((mx + dx, my), 0.022, color=SLATE, zorder=7))
arrow(ax, (3.7, 1.55), pts[0] - (0.1, 0.25), SLATE, rad=-0.2, scale=16,
      lw=2)

# Four projects the crowd works on.
centres = [6.1, 8.75, 11.4, 14.2]
def loop_glyph(ax, x, y, colour, r=0.16):
    """A small ring with an arrowhead: the loop a project runs in."""
    t = np.linspace(np.radians(40), np.radians(340), 40)
    ax.plot(x + r * np.cos(t), y + r * np.sin(t), color=colour, lw=2.4,
            solid_capstyle="round", zorder=6)
    ax.add_patch(FancyArrowPatch(
        (x + r * np.cos(t[-3]), y + r * np.sin(t[-3])),
        (x + r * np.cos(t[-1]), y + r * np.sin(t[-1])),
        arrowstyle="-|>", mutation_scale=12, color=colour, lw=2.4,
        zorder=6))


names = ["Ebola outbreak size", "Ebola hub port", "fine-tuning",
         "ComposableRecurrences"]
loops = [TEAL, BRICK, SLATE, BRICK]
for cx, draw, name, i, loop in zip(centres,
                                   [outbreak, porting, finetune, japan],
                                   names, (1, 5, 9, 12), loops):
    draw(ax, cx)
    label(ax, cx, name)
    p0 = (pts[i][0], pts[i][1] - 0.28)
    arrow(ax, p0, (cx, 1.75), loop, lw=2.6, scale=16)
    loop_glyph(ax, (p0[0] + cx) / 2 + 0.32, (p0[1] + 1.75) / 2, loop)

fig.savefig("figures/whoisai-title.png", dpi=160, transparent=True)
print("wrote figures/whoisai-title.png")
