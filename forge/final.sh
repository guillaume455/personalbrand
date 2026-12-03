#!/bin/bash
# FORGE série 1 : version finale d'un reel à partir de renders/raw.mp4 (image) et assets/audio/mix.wav (son).
# bash forge/final.sh <projet>   ; SPEED (défaut 1.12) accélère image et son (voix sans changement de timbre),
# LUFS (défaut -16) est le volume final, crête limitée à -2 dBTP.
set -euo pipefail
P=$1; SPEED=${SPEED:-1.12}; LUFS=${LUFS:-16}
I=$(ffmpeg -i "$P/assets/audio/mix.wav" -af loudnorm=print_format=summary -f null - 2>&1 | awk '/Input Integrated/{print $3}')
G=$(python3 -c "print(round(-$LUFS-($I),2))")
ffmpeg -y -loglevel error -i "$P/renders/raw.mp4" -i "$P/assets/audio/mix.wav" -map 0:v -map 1:a \
  -filter:v "setpts=PTS/$SPEED,fps=30" -c:v libx264 -preset medium -crf 18 -pix_fmt yuv420p \
  -filter:a "atempo=$SPEED,volume=${G}dB,alimiter=limit=0.79:level=false" -c:a aac -b:a 192k -ar 48000 \
  -movflags +faststart -shortest "$P/renders/$P.mp4"
echo "$P: x$SPEED, $(ffprobe -v error -show_entries format=duration -of csv=p=0 "$P/renders/$P.mp4" | cut -c1-5) s, $(ffmpeg -i "$P/renders/$P.mp4" -af ebur128=peak=true -f null - 2>&1 | grep -A1 Integrated | tail -1 | xargs)"
