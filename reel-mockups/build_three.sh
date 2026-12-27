#!/bin/sh
# usage: build_three.sh <folder with node_modules/three and node_modules/esbuild>
cd "$(dirname "$0")" && for f in "main three_reel" "face3d face3d"; do set -- "$1" $f; NODE_PATH="$1/node_modules" "$1/node_modules/.bin/esbuild" three-src/$2.js --bundle --minify-whitespace --minify-syntax --outfile=$3.js --log-level=error; done
