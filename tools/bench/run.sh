#!/bin/bash
# run.sh MODE TEST ROUNDS PROGRAM...: MODE is rows or photos. The data of the test must already be there (datos.py).
# BENCH_W is the working folder (~/.cache/blodo-bench), BLODO the build to measure (./blodo of the checkout).
set -e
G=$(dirname "$(realpath "$0")"); export BENCH_W=${BENCH_W:-$HOME/.cache/blodo-bench}; W=$BENCH_W; J=$W/jaula; mode=$1; test=$2; shift 2
mkdir -p "$J/opt/guiones" "$J/opt/blodo/assets" "$J/out" "$W/log"
cp "${BLODO:-$G/../../blodo}" "$J/opt/blodo/explorer"; cp -rL "$G/../../app/assets/." "$J/opt/blodo/assets/"
cp "$G"/{bench.py,prep.sh,rects.py,keys.py} "$G/../tests/nest.py" "$J/opt/guiones/"
set +e
"$G/jaula.sh" bash -c '/opt/guiones/prep.sh '"$mode"' >/dev/null 2>&1; exec env '"${CALIB:+CALIB=1 }${TRACE:+TRACE=1 }${LIMIT:+LIMIT=$LIMIT }${STRACE:+STRACE=1 }"'python3 /opt/guiones/bench.py '"$test"' "$@"' - "$@" > "$W/log/bench-$test.log" 2>&1
echo "$test rc=$?"; grep -E '^ROW|Traceback|Error:|^  File' "$W/log/bench-$test.log" | grep -v portal
