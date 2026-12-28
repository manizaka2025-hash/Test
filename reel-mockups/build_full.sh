#!/bin/bash
# Full 32 s reels. ./build_full.sh [fps] [arc waveform keyframe cutpaste broadcast podcast studio]
cd "$(dirname "$0")"; mkdir -p output; fps=${1:-60}; shift
for k in ${*:-arc waveform keyframe cutpaste broadcast podcast studio}; do n=$k; [ $k = arc ] || n=${k}_full
  (python3 full_audio.py $k && node render_full.js $n $fps 1) & done; wait
