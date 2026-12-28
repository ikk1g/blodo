# Blodo frente a otros gestores, portátil Omarchy (28-12-2026)

Cada celda: **mediana [mínimo-máximo]**, 5 rondas con orden rotado.

## Equipo
AMD Ryzen 5 5600H (12 hilos), 16 GB, Omarchy, núcleo 7.3.10-6, Mesa 26.3.1, Hyprland 0.57.2, btrfs, 1920x1200 a escala 1,6.
Las rondas contadas (las dos tandas) se hicieron **enchufado y con perfil `performance`** (batería del 29 al 65 %, cargando). Al empezar la sesión iba con batería y en `balanced`; el cambio no lo hizo el banco.

## Versiones
| Programa | Versión | Vista de serie |
|---|---|---|
| Blodo | AppImage del run 52335670145 (`104e615`, rama ci/appimage) | lista |
| Flea | 0.6.1 (paquete instalado) | lista |
| Folio | 0.8.7 (paquete instalado) | columnas |
| Strata | 1.5.1 (tarball oficial) | columnas |
| Maia | 0.8.1 (tarball oficial) | lista |
| OpenXplorer | 2.1.11 (paquete oficial, desempaquetado) | detalles |

Descargas con SHA-256 comprobado. Nautilus, Dolphin, Thunar y Nemo no están instalados: fuera.

## Método
- Banco propio (`bench.py`); el de `tools/bench/` pide KWin y módulos que aquí no hay.
- Cada ejecución en `bwrap`, con HOME, XDG y `/tmp` propios y un D-Bus sin activación de servicios (sin portales ni gvfs).
- Salida virtual de Hyprland, sin animaciones de ventana. Blodo se mide **extraído** (el AppImage no monta dentro de la jaula).
- Capturas con `grim` cada ~45 ms (esa es la resolución). Ventana: primera captura distinta. Nombres: primera captura donde OCR lee los nombres. Quieto: último cambio antes de 2 s sin cambios y CPU < 10 %.
- PSS y CPU: todos los procesos del programa, sin bwrap ni D-Bus.
- Cachés de sombreadores de GPU precalentadas por programa (también `icd`/pipeline donde existen). Caché de disco caliente. Sin caché de miniaturas, índices ni la caché `prefetch` de Flea.

> En las tablas generales el tiempo se sella **al empezar** cada captura (~45 ms), así que puede quedarse corto hasta esa cantidad. Para Blodo, Flea y Maia en tiempos valen las del desempate.

### 2.000 fotos y vídeos en cuadrícula, sin miniaturas en caché
| Programa | Ventana (ms) | Nombres (ms) | Todo quieto (ms) | CPU (s) | PSS (MB) | Rondas | Avisos |
|---|---|---|---|---|---|---|---|
| blodo | 110 [107-125] | 110 [107-125] | 1640 [1575-1767] | 9.18 [8.74-9.49] | 34 [34-34] | 5 |  |
| flea | 111 [77-113] | 111 [77-113] | 358 [342-384] | 0.98 [0.94-1.00] | 72 [72-73] | 5 |  |
| folio | 187 [177-224] | 398 [316-439] | 662 [653-687] | 2.97 [2.89-3.01] | 90 [90-91] | 5 |  |

### Arranque en carpeta normal (35 entradas)
| Programa | Ventana (ms) | Nombres (ms) | Todo quieto (ms) | CPU (s) | PSS (MB) | Rondas | Avisos |
|---|---|---|---|---|---|---|---|
| flea | 100 [99-101] | 100 [99-101] | 231 [215-248] | 0.15 [0.15-0.16] | 47 [46-47] | 5 |  |
| blodo | 101 [100-101] | 101 [100-101] | 101 [100-101] | 0.05 [0.05-0.06] | 26 [26-26] | 5 |  |
| maia | 105 [103-119] | 105 [103-119] | 147 [144-160] | 0.26 [0.25-0.27] | 45 [44-45] | 5 |  |
| strata | 137 [133-176] | 176 [134-187] | 225 [188-229] | 0.19 [0.19-0.20] | 87 [87-87] | 5 |  |
| openx | 288 [259-303] | 304 [288-342] | 379 [336-1113] | 0.52 [0.47-0.54] | 87 [73-92] | 5 |  |
| folio | 201 [200-217] | 350 [339-364] | 452 [437-461] | 0.22 [0.22-0.23] | 84 [84-84] | 5 |  |

### 100.000 ficheros vacíos
| Programa | Ventana (ms) | Nombres (ms) | Todo quieto (ms) | CPU (s) | PSS (MB) | Rondas | Avisos |
|---|---|---|---|---|---|---|---|
| blodo | 111 [108-114] | 111 [108-114] | 111 [108-114] | 0.29 [0.27-0.30] | 41 [41-41] | 5 |  |
| flea | 101 [100-105] | 145 [105-150] | 145 [105-150] | 0.19 [0.18-0.20] | 51 [51-51] | 5 |  |
| maia | 118 [112-120] | 195 [189-196] | 231 [225-233] | 0.64 [0.63-0.66] | 56 [56-56] | 5 |  |
| strata | 137 [131-142] | 395 [357-401] | 395 [357-401] | 0.45 [0.44-0.45] | 166 [165-166] | 5 |  |
| openx | 277 [266-325] | 620 [418-622] | 1141 [1110-1338] | 1.93 [1.90-1.96] | 268 [245-271] | 5 |  |
| folio | 205 [202-223] | 653 [650-673] | 690 [673-693] | 0.71 [0.70-0.71] | 217 [216-218] | 5 |  |

### Búsqueda en árbol de 100.000
| Programa | Primer resultado (ms) | Completo (ms) | CPU (s) | PSS (MB) | Rondas | Avisos |
|---|---|---|---|---|---|---|
| blodo | 203 [197-233] | 249 [246-287] | 0.06 [0.05-0.06] | 35 [35-35] | 5 |  |
| flea | 211 [203-217] | 254 [253-261] | 0.15 [0.14-0.17] | 62 [59-62] | 5 |  |
| maia | 303 [285-342] | 303 [285-342] | 0.63 [0.61-0.66] | 52 [52-53] | 5 |  |
| openx | 489 [479-512] | 5001 [1015-5009] | 1.33 [1.30-1.33] | 142 [127-147] | 5 |  |
| strata | 711 [690-770] | 866 [827-914] | 0.85 [0.84-0.99] | 131 [131-132] | 5 |  |
### Miniaturas visibles en cuadrícula
| Flea | Blodo | Folio |
|---|---|---|
| 35 | 18 enteras + 6 cortadas | 24 |

Flea enseña bastantes más (iconos más pequeños). **Blodo gasta unas 9 veces la CPU de Flea y tarda más en acabar, con menos miniaturas a la vista.**

Fuera de esta prueba: Maia y OpenXplorer tienen cuadrícula, pero no se consiguió fijarla desde su HOME de prueba; Strata arranca en cuadrícula con el ajuste pero no genera miniaturas de vídeo (8 s esperando; al cambiar con `Ctrl+2` sí aparecen).
La prueba de fotos en lista se retira del informe (`media.csv` queda como dato, no para publicar).

## Desempate Blodo / Flea / Maia (segunda ronda)
Salida virtual a 240 Hz, capturando solo tres filas de nombres: **un paso de ~11 ms** (esa es la resolución). 10 rondas alternando. Tiempo desde el lanzamiento hasta ver los nombres, punto medio de la captura.

| Prueba | Blodo | Flea | Maia | Lectura |
|---|---|---|---|---|
| Carpeta normal (ms) | 154 [144-166] | 140 [131-150] | 132 [130-140] | **Blodo pierde con Maia** (~22 ms, sin solaparse); con Flea los rangos se solapan |
| 100.000 (ms) | 149 [126-179] | 149 [142-156] | 199 [188-215] | Blodo y Flea empatan; Maia detrás |

No se hizo el contraste con `WAYLAND_DEBUG`; se usó la captura rápida.

## Dónde pierde o empata Blodo
- Fotos en cuadrícula: la mayor diferencia en contra, en CPU y tiempo hasta acabar, frente a Flea y Folio (CPU).
- Carpeta normal: nombres ~22 ms después que Maia; empate con Flea.
- 100.000 ficheros: empate con Flea en nombres; más CPU (0,29 s frente a 0,19 s).
- Búsqueda: empate con Flea.

## AppImage
| | Ventana (ms) | PSS (MB) |
|---|---|---|
| AppImage | 119 [118-124] | 33 [32-33] |
| Extraído | 85 [83-90] | 33 [33-33] |

10 veces alternando, hasta el evento `openwindow` de Hyprland, fuera de la jaula. Coste del empaquetado: **+34 ms**.

### Reempaquetado (mismo runtime y contenido)
10 veces alternando, hasta `openwindow`.

| Variante | Ventana (ms) | Tamaño (MB) |
|---|---|---|
| Extraído | 88 [86-91] | 14,7 (carpeta) |
| Sin comprimir | 104 [102-107] | 15,6 |
| zstd 128K, ficheros >512K sin comprimir | 105 [102-110] | 15,4 |
| Actual (zstd 128K) | 125 [123-130] | 6,4 |
| zstd bloques 1M | 128 [123-132] | 6,4 |

En qué se va la diferencia (~37 ms en esta tanda):
- Montar FUSE: 3,5 ms, igual en todas.
- Descomprimir: ~15 ms (leer binario y wgpu del montaje: 24 ms comprimido, 8,6 sin comprimir). Dejar sin comprimir solo los ficheros grandes recupera ~20 ms.
- Quedan ~16 ms que no se separaron (arranque del runtime y accesos por FUSE). El enlazado carga los mismos binarios en ambos casos.

Uso en ventana real: se ve bien; flechas, vista rápida de vídeo, filtro, `Ctrl+F`, clic, cuadrícula con miniaturas de fotos y vídeos y menú derecho funcionan. No se probaron doble clic, rueda ni arrastrar.
- **Fallo:** la barra lateral muestra el montaje del propio AppImage (`.mount_Blo…`, «0 B free») como si fuera una unidad.
- Salida: solo `xkbcommon: ERROR … unrecognized keysym "dead_hamza"` (del fichero Compose del sistema). Cierre limpio, sin montajes sobrantes.

## Dudas
- Tablas generales con capturas cada ~45 ms; el desempate, ~11 ms y a 240 Hz, por eso sus cifras absolutas no coinciden.
- Búsqueda: se mide desde `Ctrl+F` e incluye 150 ms fijos antes de teclear, iguales para todos.
- Maia necesita `Ctrl+E` (aplanar el árbol) además del filtro.
- OpenXplorer en búsqueda: se le manda Enter y la caja quedó con parte del texto; en una ronda apareció un aviso de «aplicación predeterminada» (dentro de la jaula; la del usuario no cambió). Su «completo» (1-5 s) **no es fiable**.
- Folio no entra en búsqueda: con `Ctrl+F` responde «No matches». No se investigó si es el programa o la forma de probarlo. Además, en la carpeta normal su columna enseña 3 de las 5 carpetas, sin explicación.
- Maia y OpenXplorer arrancan con la bienvenida / el aviso de predeterminado ya descartados.
- El portátil era de uso diario; la carga al empezar la búsqueda era 4,3 (cola de la prueba anterior).
- Blodo es el binario de CI; los demás, los publicados por cada proyecto.

## Rondas
Todas en `arranque.csv`, `100k.csv`, `rejilla.csv`, `fino.csv`, `busqueda.csv`, `appimage.csv` y `reempaque.csv`.
