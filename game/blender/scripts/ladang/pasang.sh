#!/bin/bash
# Salin hasil ke game: pasang.sh <folder hasil>
D="$(cd "$(dirname "$0")/../../.." && pwd)"
A="$D/godot/assets/ladang"; mkdir -p "$A" "$D/blender/ladang"
cp "$1"/*.glb "$A"/ ; cp "$1"/T_*.webp "$A"/ ; cp "$1"/T_*.png "$A"/ 2>/dev/null ; cp "$1"/*.blend "$D/blender/ladang"/
