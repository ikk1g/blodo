#!/usr/bin/env bash
# medir.sh A PRUEBA RONDAS [B]   A y B: base, flea, maia o ruta a un binario de Blodo.
# PRUEBA: normal | 100k | 100k-memoria | videos | buscar | gpu | inactivo
# Tiene la máquina en exclusiva: espera a que acaben los pesado.sh y no deja empezar más.
here="$(cd "$(dirname "$0")" && pwd)"
[ -n "${PESADO_DENTRO:-}" ] && { echo "medir.sh no puede ir dentro de pesado.sh (se bloquearía)" >&2; exit 2; }
# HOME real de la sesión, aunque se llame desde un shell con entorno.sh cargado.
export HOME="$(getent passwd "$(id -u)" | cut -d: -f6)"
unset XDG_CACHE_HOME XDG_CONFIG_HOME XDG_DATA_HOME LD_LIBRARY_PATH
exec 8>"$here/turno"; flock -n 8 || { echo "  esperando: otra medida en marcha"; flock 8; }
exec 9>"$here/cerrojo"; flock -n 9 || { echo "  esperando: acaban las tareas pesadas"; flock 9; }
exec /usr/bin/python3 "$here/medir.py" "$@"
