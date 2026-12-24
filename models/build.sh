#!/bin/sh
# Assemble each model into dist/<name>, a self-contained folder that any static server can host.
cd "$(dirname "$0")" && rm -rf dist
for m in earth dna generator; do mkdir -p dist/$m && cp -r shared/* $m/* dist/$m/; done
echo "Built. Try: python3 -m http.server -d models/dist"
