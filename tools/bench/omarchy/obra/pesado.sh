#!/usr/bin/env bash
# pesado.sh ORDEN [ARGS...]   Para todo lo pesado (compilar, blood test).
# Como mucho dos a la vez, con nice, y nunca mientras alguien mide o espera para medir.
obra="$(cd "$(dirname "$0")" && pwd)"
[ $# -gt 0 ] || { echo "uso: pesado.sh ORDEN [ARGS...]" >&2; exit 2; }
# Ya dentro de otro pesado.sh: no se piden cerrojos otra vez (se bloquearían entre sí).
[ -n "${PESADO_DENTRO:-}" ] && exec "$@"
while :; do
    for i in 1 2; do
        exec 7>"$obra/hueco$i.lock"
        flock -n 7 && break 2
    done
    sleep 3
done
exec 8>"$obra/turno"; flock -s 8        # espera si hay alguien midiendo o esperando para medir
exec 9>"$obra/cerrojo"; flock -s 9
exec 8>&-
export PESADO_DENTRO=1
exec nice -n 10 "$@"
