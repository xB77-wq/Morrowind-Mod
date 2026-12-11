#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
source .tools/env.sh
mkdir -p reports
export LIBGL_ALWAYS_SOFTWARE=1
{
  "$BLENDER" --version
  "$OPENMW" --version
  python3 --version
  ffmpeg -version | sed -n '1p'
  lua5.4 -v
  xvfb-run -a glxinfo -B
  for executable in "$OPENMW_CS" "$BSATOOL" "$ESMTOOL" "$NIFSKOPE"; do
    echo "Found $executable"
    if file "$executable" | grep -q ELF; then
      result=$(ldd "$executable" 2>&1); printf '%s\n' "$result"
      if grep -q 'not found' <<< "$result"; then exit 1; fi
    fi
  done
  "$BLENDER" --background --factory-startup --python-exit-code 1 --python tests/blender_smoke.py
} 2>&1 | tee reports/toolchain.log
