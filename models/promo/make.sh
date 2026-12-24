#!/usr/bin/env bash
# Renders the promo: ./make.sh <workDir>   Needs ../dist (build.sh), ../html (build-html.sh), Playwright and ffmpeg.
set -e; cd "$(dirname "$0")"; W=${1:?work folder}; mkdir -p "$W" out; P=
for s in "0 299" "300 589" "590 869" "870 99999"; do node film.js "$W" $s & P="$P $!"; done
for p in $P; do wait $p; done
python3 sound.py "$W/timing.json" "$W/taps.wav"
ffmpeg -y -loglevel error -framerate 30 -i "$W/%05d.png" -i "$W/taps.wav" -vf "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p" -c:v libx264 -preset medium -crf 15 -colorspace bt709 -color_primaries bt709 -color_trc bt709 -c:a aac -b:a 192k -movflags +faststart "out/Inside the Earth promo 9x16.mp4"
