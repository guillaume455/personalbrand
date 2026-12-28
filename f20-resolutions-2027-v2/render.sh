#!/usr/bin/env bash
# Rend les 4 variantes de la V2 : bash render.sh [A B C D]   (sorties dans ../exports/reel-resolutions-2027-v2/)
set -euo pipefail
cd "$(dirname "$0")"
export PW=${PW:-/opt/node-tools/node_modules/playwright}
OUT=../exports/reel-resolutions-2027-v2; mkdir -p "$OUT"
pgrep -f "http.server 8773" >/dev/null || { python3 -m http.server 8773 >/dev/null 2>&1 & sleep 1; }
for V in ${@:-A B C D}; do
  V=$V node render.mjs --cues "$OUT/cues-$V.json" >/dev/null
  python3 mix.py "$OUT/cues-$V.json" "$OUT/son-$V.wav"
  V=$V node render.mjs "$OUT/forge-resolutions-2027-v2-$V.mp4" "$OUT/son-$V.wav" >/dev/null &
done
wait
