#!/bin/bash
# ./build.sh [fps] [concept...]   e.g. ./build.sh 60 timeline     needs: python3+numpy+scipy, node+playwright, ffmpeg
cd "$(dirname "$0")"; mkdir -p output; fps=${1:-30}; shift
ks=${*:-timeline waveform keyframe cutpaste broadcast}
for k in $ks; do (python3 audio.py $k && node render.js $k $fps) & done; wait
