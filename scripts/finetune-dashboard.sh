#!/usr/bin/env bash
# Crop the fine-tuning dashboard to its status tiles and loss plots, from
# the full-resolution screenshot in bdbv-hub-modelling, so the text is
# readable on a slide.
# Usage: ./scripts/finetune-dashboard.sh [path to bdbv-hub-modelling]
set -euo pipefail
repo="${1:-$HOME/code/seabbs/bdbv-hub-modelling}"
root="$(cd "$(dirname "$0")/.." && pwd)"
magick "$repo/paper/figures/dashboard-2026-11-16.png" \
  -crop 1320x490+40+10 +repage \
  "$root/figures/finetune-dashboard.png"
