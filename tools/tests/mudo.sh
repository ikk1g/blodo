#!/bin/sh
# Runs a command with a network folder whose server never answers, in /dev/shm/explorer-mudo/casa/servidor.
# Only that command sees it. With --enlace there is also a link that leads there.
#   T=40 tools/tests/mudo.sh tools/tests/nest.sh tools/tests/nest_mudo.py
exec unshare -Um --map-current-user --keep-caps python3 "$(dirname "$(realpath "$0")")/mudo.py" "$@"
