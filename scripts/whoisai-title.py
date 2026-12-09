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
for x, y, name, colour in [(7.2, 3.62, "docs", TEAL),
                           (10.3, 3.62, "workflow", SLATE),
                           (7.2, 2.42, "tests", TEAL),
                           (10.3, 2.42, "targets", BRICK)]:
    box(ax, x, y, 1.05, 0.32, name, colour, size=11, fill="white")

RY, RB = 3.02, 0.42  # rings sit between the rails


def ring(ax, cx, a, colour, n_heads=3):
    """A loop of work, drawn as a ring with clockwise arrowheads."""
    t = np.linspace(0, 2 * np.pi, 200)
    ax.plot(cx + a * np.cos(t), RY + RB * np.sin(t), color=colour, lw=2.6,
            zorder=2)
    for k in range(n_heads):
        t0 = np.pi / 2 - (k + 0.5) * 2 * np.pi / n_heads
        p = (cx + a * np.cos(t0), RY + RB * np.sin(t0))
        q = (cx + a * np.cos(t0 - 0.12), RY + RB * np.sin(t0 - 0.12))
        ax.add_patch(FancyArrowPatch(p, q, arrowstyle="-|>",
                                     mutation_scale=16, color=colour, lw=0,
                                     zorder=3))


def on_ring(cx, a, deg):
    t = np.radians(deg)
    return cx + a * np.cos(t), RY + RB * np.sin(t)


def pause(ax, x, y):
    """Work stops here for a person."""
    ax.add_patch(FancyBboxPatch((x - 0.13, y - 0.11), 0.26, 0.22,
                                boxstyle="round,pad=0,rounding_size=0.05",
                                facecolor="white", edgecolor=BRICK, lw=1.8,
                                zorder=8))
    for dx in (-0.04, 0.04):
        ax.add_patch(FancyBboxPatch((x + dx - 0.017, y - 0.06), 0.034, 0.12,
                                    boxstyle="round,pad=0", facecolor=BRICK,
                                    edgecolor="none", zorder=9))


# Person in the loop: Sam on the loop, with one agent.
TX, TA = 5.65, 0.95
ring(ax, TX, TA, TEAL)
avatar(ax, "sam.jpg", *on_ring(TX, TA, 90), 0.42, BRICK)
avatar(ax, "seabbs-bot.jpg", *on_ring(TX, TA, 330), 0.4, SLATE)
avatar(ax, "seabbs-review-bot.jpg", *on_ring(TX, TA, 210), 0.4, SLATE)

# Twilight factory: agents on the loop, a pause for Sam to merge.
SX, SA = 8.75, 0.95
ring(ax, SX, SA, SLATE)
for deg, k in [(90, 0), (20, 1), (320, 0), (250, 1)]:
    avatar(ax, BOTS[k], *on_ring(SX, SA, deg), 0.38, SLATE, alpha=0.9)
pause(ax, *on_ring(SX, SA, 160))
avatar(ax, "sam.jpg", *on_ring(SX, SA, 200), 0.36, BRICK)
avatar(ax, "seabbs-bot.jpg", SX, RY, 0.36, SLATE)

# Dark factory: a crowd on the loop; Sam outside, steering.
DX, DA = 13.1, 2.1
ring(ax, DX, DA, BRICK, n_heads=4)
for k, dx in enumerate(np.linspace(-1.6, 1.6, 5)):
    for sign in (1, -1):
        deg = sign * np.degrees(np.arccos(dx / DA))
        avatar(ax, BOTS[(k + (sign > 0)) % 2], *on_ring(DX, DA, deg), 0.34,
               SLATE, alpha=0.9)
avatar(ax, "seabbs-bot.jpg", DX, RY, 0.38, SLATE)
for k, dx in enumerate((-0.6, -0.33, 0.33, 0.6)):
    avatar(ax, BOTS[k % 2], DX + dx, RY, 0.26, SLATE, alpha=0.85)
sx, sy = 15.6, 2.0
avatar(ax, "sam.jpg", sx, sy, 0.42, BRICK, alpha=0.85)
arrow(ax, (sx - 0.05, sy + 0.24), on_ring(DX, DA, 340), BRICK, scale=12,
      lw=1.6)

# seabbs-bot hands work into the loops.
arrow(ax, (3.7, 1.55), on_ring(TX, TA, 200), SLATE, rad=-0.2, scale=16,
      lw=2)

# The projects, under the loop each ran in.
centres = [5.65, 8.75, 11.8, 14.5]
names = ["Ebola outbreak size", "fine-tuning", "Ebola hub port",
         "ComposableRecurrences"]
starts = [on_ring(TX, TA, 270), on_ring(SX, SA, 270),
          on_ring(DX, DA, 235), on_ring(DX, DA, 310)]
loops = [TEAL, SLATE, BRICK, BRICK]
for cx, draw, name, p0, loop in zip(centres,
                                    [outbreak, finetune, porting, japan],
                                    names, starts, loops):
    draw(ax, cx)
    label(ax, cx, name)
    arrow(ax, (p0[0], p0[1] - 0.2), (cx, 1.75), loop, lw=2.6, scale=16)

fig.savefig("figures/whoisai-title.png", dpi=160, transparent=True)
print("wrote figures/whoisai-title.png")
