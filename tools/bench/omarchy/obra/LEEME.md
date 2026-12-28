# Trabajar en los tiempos y la memoria de Blodo en este portátil

    W=~/.cache/explorer-medidas
    O=$W/obra

Todo dentro de `$W`. El checkout del usuario no se toca. Perfil y mejoras propuestas: `PERFIL.md`.

## 1. Árbol propio (dentro de $W, o medir.sh lo rechaza)

    git -C $O/base worktree add $O/arboles/MINOMBRE -b MIRAMA 9ea7004

## 2. Compilar y probar (nunca fuera de pesado.sh)

    $O/compilar.sh $O/arboles/MINOMBRE --no-pgo      # ~60 s; sin --no-pgo ~130 s; deja ./blodo

    ( . $O/entorno.sh; cd $O/arboles/MINOMBRE && BLOOD_CC="$PWD/clang-wgpu" $O/pesado.sh blood test )   # ~22 s, 352 pruebas

`entorno.sh` cambia HOME: úsalo en un subshell, como arriba. Cualquier otra cosa pesada: `$O/pesado.sh ORDEN...`.

## 3. Medir

    $O/medir.sh base PRUEBA RONDAS $O/arboles/MINOMBRE/blodo

PRUEBA: `normal`, `100k`, `100k-memoria`, `videos`, `buscar`, `gpu` (memoria de gráfica residente, 3 s quieto), `inactivo` (PSS, privada y residente tras 10 s).
A y B pueden ser dos binarios cualesquiera de dentro de `$W` (con `app/assets` al lado), `base`, `flea` o `maia`. Se alternan. CSV en `$O/medidas/`.
`base` es `$O/base/blodo`, compilado **con PGO**: compara con un binario compilado igual, o compila tu base sin PGO.

## Cerrojos
- `medir.sh` tiene la máquina en exclusiva (`flock -x $O/cerrojo`); `pesado.sh` lo coge compartido, con dos huecos y `nice`.
- Si alguien espera para medir (`$O/turno`), no empieza ningún pesado nuevo.
- No metas `medir.sh` dentro de `pesado.sh`. No dejes procesos en segundo plano bajo `pesado.sh`: retienen el cerrojo (`lslocks` dice quién).
- Los cerrojos solo sirven entre quienes usan estos guiones.

## Ruido (mismo binario contra sí mismo): menos que esto no es una mejora
| prueba | rondas | diferencia de medianas |
|---|---|---|
| normal | 12 | nombres ~4 ms (con 3 rondas, ~10 ms) |
| 100k | 8 | nombres ~7 ms; CPU 0,005 s; PSS 0,1 MB |
| gpu | 3 | 240 / 240 MB; PSS 0,1 MB |
| inactivo | 3 (base contra una compilación sin PGO) | PSS 0,1 MB; residente 0 MB |
| videos, buscar, 100k-memoria | | sin medir |

El paso de captura es de 11-24 ms: para diferencias de tiempo pequeñas usa 10 rondas o más. La ventana incluye el arranque de bwrap y D-Bus.

## Sonda (cronología del arranque)
`sonda/sonda.so` (LD_PRELOAD) anota cada llamada wgpu, Wayland, fontconfig y FreeType en `$SONDA_LOG`; `sonda/exec` sella el instante previo al exec y la precarga (`SONDA_SO`). Para recompilar:

    cd $O/sonda && gcc -shared -fPIC -O2 -I$O/home/.local/wgpu-native/include $(pkg-config --cflags freetype2) sonda.c -o sonda.so -ldl && gcc -O2 exec.c -o exec
