#!/usr/bin/env bash
# Rend les 4 variantes de la V2 : bash render.sh [A B C D]   (sorties dans ../exports/reel-resolutions-2027-v2/)
# MUSIQUE=chemin.mp3 MUSIQUE_DEBUT=96 bash render.sh : ajoute une musique sous les bruitages (suffixe -musique)
# FMT=45 bash render.sh : versions 1080x1350 (suffixe -4x5). Couvertures : COVER=1 bash render.sh (image de l'accroche, t = 1,2 s)
set -euo pipefail
cd "$(dirname "$0")"
export PW=${PW:-/opt/node-tools/node_modules/playwright}
OUT=../exports/reel-resolutions-2027-v2; mkdir -p "$OUT"
SRV=""; pgrep -f "http.server 8773" >/dev/null || { python3 -m http.server 8773 >/dev/null 2>&1 & SRV=$!; sleep 1; }
PIDS=()
for V in ${@:-A B C D}; do
  SUF=""; [ "${FMT:-916}" = 45 ] && SUF="-4x5"; [ -n "${MUSIQUE:-}" ] && SUF="$SUF-musique"
  if [ -n "${COVER:-}" ]; then TMP=$(mktemp -d); V=$V node render.mjs --stills "$TMP" 1.2 >/dev/null; mv "$TMP/f_1.20.jpg" "$OUT/cover-forge-resolutions-2027-v2-$V$SUF.jpg"; rmdir "$TMP"; continue; fi
  V=$V node render.mjs --cues "$OUT/cues-$V.json" >/dev/null
  python3 mix.py "$OUT/cues-$V.json" "$OUT/son-$V.wav"
  V=$V node render.mjs "$OUT/forge-resolutions-2027-v2-$V$SUF.mp4" "$OUT/son-$V.wav" >/dev/null & PIDS+=($!)
done
if [ ${#PIDS[@]} -gt 0 ]; then wait "${PIDS[@]}"; fi
if [ -n "$SRV" ]; then kill "$SRV"; fi
rm -f "$OUT"/cues-?.json "$OUT"/son-?.wav
