#!/bin/sh
# usage: build_three.sh <folder with node_modules/three and node_modules/esbuild>
cd "$(dirname "$0")" && NODE_PATH="$1/node_modules" "$1/node_modules/.bin/esbuild" three-src/main.js --bundle --minify-whitespace --minify-syntax --outfile=three_reel.js --log-level=error
