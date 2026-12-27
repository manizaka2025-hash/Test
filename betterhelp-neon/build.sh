#!/bin/bash
# Full build -> output/betterhelp-neon.mp4   (first: npm i in ../betterhelp-glass, and ../betterhelp-signup/fetch_assets.sh)
set -e; cd "$(dirname "$0")"; mkdir -p tex output; [ -d assets ] || { cp -r ../betterhelp-signup/assets assets; cp ../betterhelp-signup/logo.js .; }
./prep.sh; python3 sound.py; node render.cjs --out output/silent.mp4 --fps 60 --sub 8
ffmpeg -y -loglevel error -i output/mix.wav -af "volume=7.4dB,alimiter=limit=0.84:attack=3:release=80:level=false" -ar 48000 -c:a pcm_s24le output/master.wav
ffmpeg -y -loglevel error -i output/silent.mp4 -i output/master.wav -c:v copy -c:a aac -b:a 320k -movflags +faststart output/betterhelp-neon.mp4
