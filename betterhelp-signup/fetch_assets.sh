#!/bin/bash
# Pulls BetterHelp's logo and artwork plus the open-licensed Overpass and Inter fonts into assets/. Not committed.
set -e; cd "$(dirname "$0")"; mkdir -p assets; P=https://assets.betterhelp.com/betterhelp_two
curl -fsSL -o assets/icon-white.svg $P/bh-logos/logo-icon-white.svg; curl -fsSL -o assets/logo-white.svg $P/bh-logos/logo-white.svg; curl -fsSL -o assets/tex.png $P/css-elements/bg-texture.png
for n in individual couples teen; do curl -fsSL -o assets/$n.png $P/illustrations/hp_illustrated_buttons_desktop_${n}_default.png; curl -fsSL -o assets/${n}_mv.png $P/illustrations/hp_illustrated_buttons_desktop_${n}_movement.png; done
D=$(mktemp -d); (cd $D; npm init -y >/dev/null; npm i --silent @fontsource-variable/overpass @fontsource-variable/inter)
for f in overpass inter; do cp $D/node_modules/@fontsource-variable/$f/files/$f-latin-wght-normal.woff2 assets/$f.woff2; done; rm -rf "$D"
python3 widen.py
python3 -c "import json;r=lambda n:json.dumps(open('assets/'+n+'-white.svg').read());open('logo.js','w').write('window.ICON='+r('icon')+';window.LOGO='+r('logo')+';')"
