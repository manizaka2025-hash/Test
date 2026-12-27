#!/bin/bash
# Pulls the brand assets (fonts, logo, textures, headshots) from menstherapy.online into assets/. They are not committed.
set -e; cd "$(dirname "$0")"; mkdir -p assets; T=https://menstherapy.online/wp-content/themes/mto; U=https://menstherapy.online/wp-content/uploads
for f in fonts/kiwari-light.woff2 fonts/kiwari-ultra-bold.woff2 images/logo_horiz.svg images/bg_hero.jpg images/bg_paper.jpg; do curl -fsSL -o "assets/$(basename $f)" "$T/$f"; done
mv assets/logo_horiz.svg assets/logo.svg
while read n u; do curl -fsSL -o /tmp/h_$n "$U/$u"; ffmpeg -y -loglevel error -f lavfi -i color=white:s=900x900 -i /tmp/h_$n -filter_complex "[1]scale=900:900[a];[0][a]overlay=format=rgb" -frames:v 1 -q:v 2 assets/$n.jpg; done <<L
marc 2025/05/Marc-Headshot-1-1.png
josh 2026/01/Josh-Headshot.png
desmond 2025/05/Desmond-Headshot-1-1.png
eugene 2025/05/Eugene-Headshot-1.jpg
tim 2025/05/Tim-Headshot-1.jpg
L
python3 -c "import re,json;s=re.sub(r'<\?xml.*?\?>','',open('assets/logo.svg').read()).replace('id=\"a\"','');open('logo.js','w').write('window.LOGO='+json.dumps(s)+';')"
