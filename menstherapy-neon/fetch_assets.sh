#!/bin/bash
# Brand assets from menstherapy.online into assets/ (not committed)
set -e; cd "$(dirname "$0")"; ../menstherapy-booking/fetch_assets.sh; cp -r ../menstherapy-booking/assets assets; cp ../menstherapy-booking/logo.js .; U=https://menstherapy.online/wp-content/uploads
while read n u; do curl -fsSL -o assets/c_$n.${u##*.} $U/$u; done <<L
marc 2025/05/Marc-Headshot-1-1.png
josh 2026/01/Josh-Headshot.png
desmond 2025/05/Desmond-Headshot-1-1.png
eugene 2025/05/Eugene-Headshot-1.jpg
tim 2025/05/Tim-Headshot-1.jpg
L
python3 cutout.py
