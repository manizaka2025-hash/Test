#!/bin/bash
# sheet.sh OUT.png t1,t2,... : contact sheet of stills
D=$(mktemp -d); H="$(cd "$(dirname "$0")"; pwd)"; node "$H/../menstherapy-booking/render.js" --html "$H/index.html" --stills "$2" --dir "$D" && ffmpeg -y -loglevel error -pattern_type glob -i "$D/*.png" -vf "scale=640:-1,tile=4x5:padding=6" -frames:v 1 "$1"; rm -rf "$D"
