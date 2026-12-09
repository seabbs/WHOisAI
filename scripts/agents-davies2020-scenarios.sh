#!/usr/bin/env bash
# Crop panel A (base, school closures, physical distancing) of figure 2 of
# Davies et al. 2020, Lancet Public Health,
# doi:10.1016/S2468-2667(20)30133-X, from the publisher's large image.
# The crop matches the region used before, at 6.5 times the resolution.
# Usage: ./scripts/agents-davies2020-scenarios.sh
set -euo pipefail
root="$(cd "$(dirname "$0")/.." && pwd)"
tmp="$(mktemp -d)"
trap 'rm -rf "$tmp"' EXIT
curl -sSfL -A "Mozilla/5.0" -o "$tmp/gr2.jpg" \
  "https://ars.els-cdn.com/content/image/1-s2.0-S246826672030133X-gr2_lrg.jpg"
magick "$tmp/gr2.jpg" -crop 2485x1302+65+0 +repage -resize 1600x \
  -strip "$root/figures/agents-davies2020-scenarios.png"
