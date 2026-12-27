#!/bin/bash
# Full build: frames (60 fps) + sound + master + mux -> output/betterhelp-signup.mp4
set -e; cd "$(dirname "$0")"; mkdir -p output
node ../menstherapy-booking/render.js --out output/silent.mp4 --fps 60 & python3 sound.py; wait
ffmpeg -y -loglevel error -i output/mix.wav -af "volume=6.7dB,alimiter=limit=0.84:attack=3:release=80:level=false" -ar 48000 -c:a pcm_s24le output/master.wav
ffmpeg -y -loglevel error -i output/silent.mp4 -i output/master.wav -c:v copy -c:a aac -b:a 320k -movflags +faststart output/betterhelp-signup.mp4
