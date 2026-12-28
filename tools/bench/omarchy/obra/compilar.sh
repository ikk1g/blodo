#!/usr/bin/env bash
# compilar.sh COPIA [opciones de tools/build.sh]   Pasa por pesado.sh (dos a la vez, nice, sin medidas).
obra="$(cd "$(dirname "$0")" && pwd)"; dir="${1:?uso: compilar.sh COPIA [--no-pgo]}"; shift
. "$obra/entorno.sh"; cd "$dir" || exit 1
exec "$obra/pesado.sh" tools/build.sh "$@"
