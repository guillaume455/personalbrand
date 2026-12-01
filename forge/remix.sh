#!/bin/bash
# FORGE série 1 : change la musique d'un reel sans refaire l'image.
# bash forge/remix.sh <projet> <musique dans banque/musiques> <début en s>
# Musique ramenée à -9.5 LUFS (niveau de coma-slim, pour garder MUS_GAIN 0.20), mix refait, puis
# renders/raw.mp4 (image) + nouveau mix -> renders/<projet>.mp4 à -14 LUFS.
set -euo pipefail
P=$1; M=$2; ST=$3
ffmpeg -y -loglevel error -i "banque/musiques/$M" -af loudnorm=I=-9.5:TP=-1:LRA=11 -ar 44100 -c:a libmp3lame -b:a 320k "$P/assets/music/musique.mp3"
sed -i "s/MUS_START=\${MUS_START:-[0-9.]*}/MUS_START=\${MUS_START:-$ST}/" "$P/build-mix.sh"
(cd "$P" && bash build-mix.sh >/dev/null)
I=$(ffmpeg -i "$P/assets/audio/mix.wav" -af loudnorm=print_format=summary -f null - 2>&1 | awk '/Input Integrated/{print $3}')
G=$(python3 -c "print(round(-14-($I),2))")
ffmpeg -y -loglevel error -i "$P/renders/raw.mp4" -i "$P/assets/audio/mix.wav" -map 0:v -map 1:a -c:v copy \
  -af "volume=${G}dB,alimiter=limit=0.89:level=false" -c:a aac -b:a 192k -ar 48000 -movflags +faststart -shortest "$P/renders/$P.mp4"
echo "$P: $M dès ${ST}s, $(ffmpeg -i "$P/renders/$P.mp4" -af ebur128 -f null - 2>&1 | grep -A1 Integrated | tail -1 | xargs)"
