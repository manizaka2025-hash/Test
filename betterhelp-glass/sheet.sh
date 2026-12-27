#!/bin/bash
# ./sheet.sh out.png t1,t2,...  contact sheet of stills
D=$(mktemp -d); node "$(dirname "$0")"/render.cjs --stills "$2" --dir $D --sub ${3:-1} && ffmpeg -y -loglevel error -pattern_type glob -i "$D/*.png" -vf "scale=400:-1:flags=lanczos,tile=6x4:padding=6" -frames:v 1 "$1"; rm -r $D
