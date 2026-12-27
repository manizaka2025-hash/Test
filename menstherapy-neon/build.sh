#!/bin/bash
# Full build -> output/menstherapy-neon.mp4   (first: npm i in ../betterhelp-glass, and ./fetch_assets.sh)
set -e; cd "$(dirname "$0")"; mkdir -p tex output; [ -e node_modules ] || ln -s ../betterhelp-glass/node_modules node_modules
./prep.sh; python3 sound.py; node render.cjs --out output/silent.mp4 --fps 60 --sub 6
ffmpeg -y -loglevel error -i output/mix.wav -af "volume=8.2dB,alimiter=limit=0.84:attack=3:release=80:level=false" -ar 48000 -c:a pcm_s24le output/master.wav
ffmpeg -y -loglevel error -i output/silent.mp4 -i output/master.wav -c:v copy -c:a aac -b:a 320k -movflags +faststart output/menstherapy-neon.mp4
