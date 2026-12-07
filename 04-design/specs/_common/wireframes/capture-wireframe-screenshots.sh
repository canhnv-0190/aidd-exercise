#!/usr/bin/env bash
# Usage: capture-wireframe-screenshots.sh SCREEN_ID OUTPUT_ASSETS_DIR [desktop|mobile]
# Writes {SCREEN_ID}_layout.png (tags hidden via ?clean) and {SCREEN_ID}_annotated.png.
set -euo pipefail
screen_id="$1"; out_dir="$2"; kind="${3:-desktop}"
here="$(cd "$(dirname "$0")" && pwd)"
chrome="/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
size="1440,1000"; [ "$kind" = "mobile" ] && size="390,844"
[ "$kind" = "desktop" ] && [ -n "${WF_HEIGHT:-}" ] && size="1440,${WF_HEIGHT}"
[ "$kind" = "mobile" ] && [ -n "${WF_HEIGHT:-}" ] && size="390,${WF_HEIGHT}"
mkdir -p "$out_dir"
profile="$(mktemp -d)"
for variant in layout annotated; do
  query=""; [ "$variant" = "layout" ] && query="?clean"
  "$chrome" --headless=new --disable-gpu --hide-scrollbars --user-data-dir="$profile" \
    --window-size="$size" --screenshot="$out_dir/${screen_id}_${variant}.png" \
    "file://$here/${screen_id}.html${query}" >/dev/null 2>&1
done
rm -rf "$profile"
ls -1 "$out_dir/${screen_id}_layout.png" "$out_dir/${screen_id}_annotated.png"
