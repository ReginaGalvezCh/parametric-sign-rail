#!/usr/bin/env bash
set -euo pipefail

cd "$(dirname "${BASH_SOURCE[0]}")/.."
config=configs/default.json
mkdir -p build
stage="$(mktemp -d build/.default.XXXXXXXX)"
trap 'rm -rf -- "$stage"' EXIT
output="$stage/output"
mkdir "$output"

python3 rail.py "$config" --output "$stage"
cp model/rail.scad "$stage/rail.scad"
"${OPENSCAD:-openscad}" -o "$output/rail.stl" "$stage/rail.scad"
"${GMSH:-gmsh}" "$stage/section.geo" -2 -format msh2 -o "$output/section.msh"
test -s "$output/rail.stl"
test -s "$output/section.msh"
cp "$stage/report.json" "$output/report.json"

if [[ -e build/default ]]; then
    rm -rf -- build/default
fi
mv "$output" build/default
