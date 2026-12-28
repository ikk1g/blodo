#!/bin/bash
# sheets.sh TEST SUFFIX...: contact sheets of the pictures of TEST, one per suffix, in ../log/sheets.
G=$(dirname "$(realpath "$0")"); W=${BENCH_W:-$HOME/.cache/blodo-bench}; P=$W/jaula/out/pics; L=$W/log/sheets; t=$1; shift; mkdir -p "$L"
for s in "$@"; do
    f=(); for v in blodo dolphin nautilus thunar nemo pcmanfm-qt cosmic; do
        if [ "$s" = pair ]; then f+=("$P/$t-$v-names-prev.png" "$P/$t-$v-names.png"); else f+=("$P/$t-$v-$s.png"); fi
    done
    python3 -I "$G/sheet.py" "$L/$t-$s.png" 4 "${f[@]}"
done
