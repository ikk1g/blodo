# Perfil de Blodo (feat/folder-icon 9ea7004) en este portátil

Enchufado, perfil `performance` (no cambiado). Ryzen 5 5600H, iGPU Cezanne, Mesa 26.3.1. No se tocó código de Blodo ni se subió nada.

## Cómo trabajar (W=~/.cache/explorer-medidas)
- Fuente y binarios base: `$W/obra/base` (`blodo` con PGO, `blodo-sinpgo`). Copia con símbolos para perf: `$W/obra/sym/blodo` (su build.sh lleva `--symbols`).
- Compilar: `$W/obra/compilar.sh RUTA_ABSOLUTA_COPIA [--no-pgo]` (máximo 2 a la vez). O `. $W/obra/entorno.sh; tools/build.sh` (cambia HOME de esa shell).
- Tiempo de compilación: **sin PGO 61-62 s, con PGO 127 s**.
- Medir: `$W/obra/medir.sh PROGRAMA normal|100k|100k-memoria|videos|buscar RONDAS [PROGRAMA2]`. PROGRAMA = base, flea, maia o ruta a un binario de Blodo dentro de $W (con `app/assets` al lado). Alterna los dos, usa `medir.lock`, espera si la CPU pasa del 15 %. CSV en `$W/obra/medidas/`.

## Ruido (base contra base)
| prueba | rondas | ventana ms | nombres ms (med [min-max]) | CPU s | PSS MB |
|---|---|---|---|---|---|
| normal | 12 | 78,2 / 78,8 | 101,0 [92,8-109,2] / 104,7 [99,2-155,0] | 0,050 / 0,050 | 25,1 / 25,1 |
| 100k | 8 | 87,8 / 86,3 | 114,0 [100,1-119,6] / 107,3 [97,8-116,9] | 0,285 / 0,280 | 39,2 / 39,3 |

- **Diferencias de menos de ~7 ms en nombres son ruido.** Con 5 ms de CPU y 0,1 MB, igual.
- **No se cumple la resolución de 11 ms**: el paso real es 11-24 ms. Con varios capturadores bajaba a 4 ms, pero retrasaba los nombres de Flea 35-48 ms, así que queda uno.
- `ventana_ms` incluye el arranque de bwrap y D-Bus (no medido aparte).
- `videos` y `buscar` solo tienen una tanda contra Flea, no contra sí mismos: su ruido no está medido. `videos` no admite maia.

## Arranque, carpeta normal (ms desde exec, mediana de 10, sonda LD_PRELOAD)
| fase | empieza | dura |
|---|---|---|
| enlazado dinámico | 0 | 2,6 |
| hilos propios, Wayland (connect + roundtrips 2,5) | 2,6 | 4,6 |
| **wgpuCreateInstance** | 7,2 | **13,6** |
| **EnumerateAdapters** | 20,7 | **10,2** |
| superficie + RequestAdapter | 31,3 | 1,7 |
| **RequestDevice** | 32,9 | **8,3** |
| capacidades de superficie, FreeType | 41,3 | 1,2 |
| shader (3,7) + pipelines (1,8) + buffers | 42,5 | 6,0 |
| fuentes (FT_New_Face 0,4, FcFontMatch 0,3) | 48,5 | 1,5 |
| SurfaceConfigure (configurar ventana) | 50,0 | 3,4 |
| composición y glifos | 53,4 | 1,5 |
| primer dibujo (subir, codificar, submit) | 54,9 | 2,1 |
| **primer present** | **57,0** | (segundo 63,2) |

Leer la carpeta va en otros hilos y no frena (35 entradas, getdents 1,4 ms). Fontconfig se inicia en otro hilo (6,4 ms). La traza propia (`EXPLORER_TRACE`) da ~54 ms. Instancia + enumerar + adaptador + dispositivo = 34 de 57 ms.

### Flea y Maia (strace, que infla los tiempos: vale el orden)
| | Flea | Maia |
|---|---|---|
| API | Vulkan (radv) | Vulkan (radv) |
| carga del driver | 22 ms, en hilo aparte | 109 ms |
| conexión Wayland | 36 ms | 57 ms |
| memoria compartida | no vista | memfd "rune-frame" a 171 ms |
| abre /dev/dri | 78 ms | 178 ms |
| ventana (con strace) | 163 ms | 264 ms |

Flea reparte driver, Wayland y GPU en hilos distintos y su ventana sale ~13 ms antes que la de Blodo (medir.sh). Abre la GPU antes de mostrarla. Maia crea un búfer compartido antes de la GPU; que pinte con él el primer fotograma es una hipótesis.

## CPU con 100.000 ficheros (~0,285 s)
perf solo ve usuario (`perf_event_paranoid=2`): 100 ms muestreados por arranque. El resto es kernel: entre 65 % (por diferencia) y 78 % (ticks por hilo). Sobre todo statx; getdents es poco (~20 ms incluso bajo strace).

| % muestras | ms | función |
|---|---|---|
| 30,3 | 30,3 | syscall (libc; statx) |
| 4,6 | 4,6 | push_folded (clave de orden) |
| 2,5 | 2,5 | std.os.statx_cpath_raw |
| 2,3 | 2,3 | __vdso_clock_gettime |
| 2,1 | 2,1 | std.Vec.push |
| 2,0 | 2,0 | std.bytes.Bytes.byte |
| 1,6 | 1,6 | stat_one |
| 1,5 | 1,5 | clock_gettime |
| 1,4 | 1,4 | key_word (ordenar) |
| 1,4 | 1,4 | qfnthunk_24e5… |
| 1,2 | 1,2 | std.os.DirCursor.next |
| 0,8 | 0,8 | BorrowedDirFd.statx_in |
| 0,7 | 0,7 | Listing.sort_par |
| 0,6 | 0,6 | view_order |
| 0,6 | 0,6 | Listing.push |

Por biblioteca (ms): libc 41,8, blodo 26,7, ld-linux 9,5 (sin símbolos; no sé qué es), wgpu 6,2. Hilos: dos de ~55-60 ms y unos ocho de 12-22 ms (trabajadores de statx). Datos: `perfil/sym*.data`, `perfil/perf-top.txt`, `perfil/hilos-100k.tsv`.

## Memoria (PSS MB / privada sucia MB)
| origen | vacío (carpeta normal) | 100.000 |
|---|---|---|
| mmap anónimo (arenas y pilas de hilos, sin separar) | 2,5 / 2,5 | 16,5 / 16,5 |
| heap (brk) | 6,0 / 6,0 | 6,6 / 6,6 |
| wgpu-native | 5,8 / 0,2 | 5,8 / 0,2 |
| Vulkan, Mesa, LLVM, capas | 5,1 / 2,3 | 5,1 / 2,3 |
| binario de Blodo | 2,9 / 0 | 2,9 / 0 |
| fuentes | 1,1 / 0,1 | 1,2 |
| otras libs + pila principal | 1,0 | 1,0 |
| **total** | **24,4 / 11,9** | **39,1 / 26,5** |

"Vacío" es la carpeta normal de 35 entradas. Las texturas no salen en PSS:

| memoria de GPU residente (fdinfo; es RAM) | normal y 100k |
|---|---|
| **Blodo** | **240 MB** |
| Flea | 48 MB |
| Maia | 50 MB |

## Tres mejoras que más prometen
Las ganancias son estimaciones a partir de estas medidas, no probadas.

**Tiempo**
1. Primer fotograma por memoria compartida (wl_shm) mientras la GPU arranca en otro hilo: hasta ~40 ms de 57. Es la más cara de hacer.
2. Abaratar la instancia y el driver (13,6 + 10,2 ms): probar `VK_DRIVER_FILES` solo radeon y sin la capa implícita lsfg-vk: quizá 3-10 ms. Ojo: quitar `EnumerateAdapters` (`pkg/ui/linux/wgpu_linux.c:817`) probablemente solo pase su coste a RequestAdapter.
3. Solapar GPU con lo demás (Wayland, fuentes, configure) y cachear pipelines: ~5-10 ms.

**CPU (100k)**
1. statx solo para lo visible cuando el orden es por nombre (`app/listing.blood`): hasta ~0,15 s de 0,285. Ordenar por tamaño o fecha seguiría pidiéndolos todos.
2. Claves de orden más baratas (push_folded, Bytes.byte, Vec.push ≈ 9 ms): ganar 3-6 ms.
3. Leer el reloj cada N entradas (≈ 4 ms): ganar ~3 ms.

**Memoria**
1. wgpu-native compilado con `MemoryHints::MemoryUsage` (`pkg/ui/README.md:99`): bloques de 128+64 MiB pasan a 8+4; GPU de 240 a ~60 MB. Hace falta Rust para compilarlo.
2. Metadatos y claves más compactos con 100k (hoy +15 MB, ~150 bytes por entrada): ganar 5-7 MB.
3. Menos hilos/arenas y sin capa lsfg-vk (0,6 MB): 1-2 MB. wgpu y Mesa apenas tienen margen.
