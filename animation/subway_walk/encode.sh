#!/usr/bin/env bash
# Encode the rendered PNG sequence into the final MP4 (1920x1080, 30fps, no audio).
# usage: ./encode.sh FRAMES_DIR OUTPUT.mp4
set -euo pipefail
FRAMES="${1:?frames dir}"
OUT="${2:-output/subway_walk_20s.mp4}"
mkdir -p "$(dirname "$OUT")"
ffmpeg -y -loglevel error -framerate 30 -i "$FRAMES/f_%04d.png" \
  -vf "eq=contrast=1.07:saturation=1.1:gamma=1.02,vignette=angle=PI/4.6,noise=alls=3:allf=t,format=yuv420p" \
  -c:v libx264 -preset slow -crf 18 -maxrate 16M -bufsize 32M -profile:v high -tune film -movflags +faststart -an "$OUT"
echo "wrote $OUT"
