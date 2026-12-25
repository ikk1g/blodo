#!/bin/sh
# Builds in $PRUEBAS/bin what the scripts here use, takes the tour of pictures into $PRUEBAS/fotos,
# and makes a home folder with made-up files. Then:
#   export PRUEBAS=/tmp/explorer-pruebas
cd "$(dirname "$(realpath "$0")")/../.." || exit 1
export PRUEBAS="${PRUEBAS:-/tmp/explorer-pruebas}" PATH="$HOME/.blood/bin:$PATH" BLOOD_CC="$PWD/clang-wgpu"
mkdir -p "$PRUEBAS/bin" "$PRUEBAS/fotos"
# The programs look for their fonts next to themselves.
ln -sfn "$PWD/app/assets" "$PRUEBAS/bin/assets"
blood check explorer || exit 1
BLOOD_CPU=native blood build explorer.main --opt 3 -o "$PRUEBAS/bin/explorer" || exit 1
BLOOD_CPU=native blood build explorer.optest.main --opt 3 -o "$PRUEBAS/bin/optest" || exit 1
blood build explorer.shots.main -o "$PRUEBAS/bin/shots" || exit 1
[ -d /dev/shm/demo-explorer ] || python3 tools/tests/demo.py /dev/shm/demo-explorer
rm -f "$PRUEBAS"/fotos/*.png
timeout 60 "$PRUEBAS/bin/shots" "$PRUEBAS/fotos" /dev/shm/demo-explorer
