#!/bin/sh
# Runs a script against a private desktop that nobody sees, on a bus that starts no services:
#   T=40 tools/tests/nest.sh tools/tests/nest_use.py
# T is the most seconds it may take. N=2 gives it another socket and folder, so several can run at once.
here=$(dirname "$(realpath "$0")")
export PRUEBAS="${PRUEBAS:-/tmp/explorer-pruebas}" NEST_SOCK=wl-explorer-test$N
export NEST="$PRUEBAS/nest$N"
mkdir -p "$NEST/config" "$NEST/cache"
unset WAYLAND_DISPLAY DISPLAY
exec timeout "${T:-60}" dbus-run-session --config-file="$here/bus.conf" -- python3 "$@"
