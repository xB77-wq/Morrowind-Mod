#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
[[ $(uname -m) == x86_64 ]] || { echo 'Requires Linux x86_64'; exit 1; }
sudo apt-get update -qq
sudo apt-get install -y curl ca-certificates xz-utils p7zip-full xvfb xauth mesa-utils libgl1-mesa-dri libglu1-mesa libegl1 libxkbcommon-x11-0 libxcb-cursor0 libqt6core6t64 libqt6gui6t64 libqt6widgets6t64 libqt6opengl6t64 libqt6openglwidgets6t64 libqt6xml6t64 libqt6network6t64 libopenal1 libpulse0 libasound2t64 ffmpeg imagemagick lua5.4 python3 git
mkdir -p .tools .downloads reports
fetch() { curl --fail --location --retry 3 --output "$2.part" "$1"; mv "$2.part" "$2"; }
blender=blender-4.5.3-linux-x64.tar.xz
openmw=OpenMW-0.52.0-RC2-Linux-x86_64.tar.xz
nif=NifSkope_2_0_2025-12-30-linuxqt6_x64.7z
fetch "https://download.blender.org/release/Blender4.5/$blender" ".downloads/$blender"
fetch "https://github.com/OpenMW/openmw/releases/download/openmw-52-rc2/$openmw" ".downloads/$openmw"
fetch "https://github.com/fo76utils/nifskope/releases/download/v2.0.dev11-20251230/$nif" ".downloads/$nif"
(cd .downloads && sha256sum "$blender" "$openmw" "$nif") > reports/download-sha256.txt
mkdir -p .tools/blender .tools/openmw .tools/nifskope
tar -xJf ".downloads/$blender" -C .tools/blender --strip-components=1
tar -xJf ".downloads/$openmw" -C .tools/openmw
7z x -y ".downloads/$nif" -o.tools/nifskope >/dev/null
python3 scripts/locate-tools.py
