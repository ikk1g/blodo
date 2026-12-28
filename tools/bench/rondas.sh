#!/bin/bash
# rondas.sh: the counted rounds of the tests that are calibrated, making and deleting the data of each.
cd "$(dirname "$(realpath "$0")")"; W=${BENCH_W:-$HOME/.cache/blodo-bench}; H=$W/jaula/home/demo; mkdir -p "$H" "$W/log"
V="blodo dolphin nautilus thunar nemo pcmanfm-qt cosmic"
python3 datos.py "$H" home
for spec in "enter100k p100k 6" "now100k p100k 6" "enter3k p3k 10" "now3k p3k 10" "start home 10"; do
    set -- $spec
    python3 datos.py "$H" $([ $2 = home ] || echo $2) && ./run.sh rows $1 $3 $V > "$W/log/counted-$1.txt"
    [ $2 = home ] || python3 datos.py "$H" rm $2
done
python3 resumen.py "$W"/jaula/out/{start,enter3k,enter100k,now3k,now100k}.csv
