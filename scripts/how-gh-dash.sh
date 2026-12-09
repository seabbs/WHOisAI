#!/usr/bin/env bash
# Capture gh-dash (the "My & Bot PRs" view) from a detached tmux session and
# render the terminal text to figures/how-gh-dash.png.
# Needs gh with the dash extension, tmux, uv, and chromium for playwright
# ("uvx --from playwright playwright install chromium"). Run outside the
# sandbox: it needs the network and the tmux socket. Check every repository
# in the image is public before committing it.
# Usage: ./scripts/how-gh-dash.sh [cols] [rows]
set -euo pipefail
cols="${1:-130}"
rows="${2:-30}"
root="$(cd "$(dirname "$0")/.." && pwd)"
tmp="$(mktemp -d)"
trap 'rm -rf "$tmp"; tmux kill-session -t ghdash 2>/dev/null || true' EXIT

# Run from an empty directory so smart filtering does not limit the view to
# one repository.
tmux new-session -d -s ghdash -x "$cols" -y "$rows" -c "$tmp" \
  'TERM=xterm-256color COLORTERM=truecolor gh dash'
sleep 20
tmux capture-pane -t ghdash -e -p > "$tmp/out.ansi"

uvx --from ansi2html ansi2html --inline -W < "$tmp/out.ansi" \
  > "$tmp/body.html"

uv run --with playwright python - "$tmp/body.html" \
  "$root/figures/how-gh-dash.png" <<'EOF'
import sys
from pathlib import Path
from playwright.sync_api import sync_playwright

body = Path(sys.argv[1]).read_text()
font = Path.home() / "Library/Fonts/SymbolsNerdFontMono-Regular.ttf"
html = f"""<html><head><style>
@font-face {{ font-family: Sym; src: url('{font.as_uri()}'); }}
body {{ margin: 0; background: #1e1e2e; }}
pre {{ margin: 0; padding: 24px; color: #cdd6f4; background: #1e1e2e;
  font: 15px/1.25 Menlo, Sym, monospace; display: inline-block; }}
</style></head><body><pre>{body}</pre></body></html>"""
page_file = Path(sys.argv[1]).with_name("page.html")
page_file.write_text(html)
with sync_playwright() as p:
    browser = p.chromium.launch()
    page = browser.new_page(device_scale_factor=2)
    page.goto(page_file.as_uri())
    page.wait_for_timeout(500)
    page.locator("pre").screenshot(path=sys.argv[2])
    browser.close()
EOF
echo "wrote $root/figures/how-gh-dash.png"
