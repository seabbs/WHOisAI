#!/usr/bin/env bash
# Render the chronofix and chronodist comparison diagram at 3200 px wide.
# Source: vignettes/figures/chronofix-chronodist.svg on chronodist main.
# Usage: ./scripts/chronodist-vs-chronofix.sh [path to chronodist checkout]
set -euo pipefail
repo="${1:-$HOME/code/seabbs/chronodist}"
root="$(cd "$(dirname "$0")/.." && pwd)"
git -C "$repo" show origin/main:vignettes/figures/chronofix-chronodist.svg |
  rsvg-convert -w 3200 -b white -o "$root/figures/chronodist-vs-chronofix.png"
