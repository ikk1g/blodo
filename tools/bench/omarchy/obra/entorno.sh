# Uso:  . ~/.cache/explorer-medidas/obra/entorno.sh ; cd <copia> ; tools/build.sh [--no-pgo]
# HOME propio: Blood, wgpu-native y cachés dentro de obra/. No instala nada.
export OBRA="${OBRA:-$HOME/.cache/explorer-medidas/obra}"
export HOME="$OBRA/home"
export XDG_CACHE_HOME="$HOME/.cache" XDG_CONFIG_HOME="$HOME/.config" XDG_DATA_HOME="$HOME/.local/share"
export PATH="$HOME/.blood/bin:$OBRA/tool/strace/usr/bin:$OBRA/tool/perf/usr/bin:/usr/local/bin:/usr/bin"
export LD_LIBRARY_PATH="$OBRA/tool/perf/usr/lib${LD_LIBRARY_PATH:+:$LD_LIBRARY_PATH}"
export BLOOD_CPU=native
