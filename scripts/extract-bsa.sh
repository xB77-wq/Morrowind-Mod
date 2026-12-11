#!/usr/bin/env bash
set -euo pipefail
[[ $# == 1 ]] || { echo 'Usage: scripts/extract-bsa.sh /path/to/Data Files'; exit 2; }
data=$(realpath "$1")
cd "$(dirname "$0")/.."
source .tools/env.sh
python3 scripts/prepare-game-data.py "$data"
for game in Morrowind Tribunal Bloodmoon; do
  archive=$(find "$data" -maxdepth 1 -type f -iname "$game.bsa" -print -quit)
  out="$(pwd)/extracted/$game"
  mkdir -p "$out"
  "$BSATOOL" extractall "$archive" "$out"
done
