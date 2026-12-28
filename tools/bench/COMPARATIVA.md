# Blodo frente a otros gestores de archivos

Medidas del 28 de diciembre de 2026, sin terminar: el resto pasa a otro equipo. Cada celda es **mediana [mínimo-máximo]**.

## Equipo
AMD Ryzen 5 5600X (12 hilos), 16 GB, Radeon RX 9060 XT (Navi 44), NVMe con ext4. CachyOS, núcleo 7.4.0-6, Mesa 26.3.3, KWin 6.8.4.

**Blodo está compilado para este procesador** (`BLOOD_CPU=native`, con PGO y LTO). Los demás son los paquetes de CachyOS.

## Versiones
| Programa | Versión | Interfaz |
|---|---|---|
| Blodo | main `bfbe0b4`, Blood 0.0.25 | propia |
| Dolphin | 26.12.0-1.1 | Qt 6.12.1, KIO 6.33.0 |
| Nautilus | 51.2-1.1 | GTK 4.24.2, libadwaita 1.10.0 |
| Thunar (con tumbler 4.20.2) | 4.20.11-1.1 | GTK 3.24.52 |
| Nemo | 6.8.7-1.1 | GTK 3.24.52 |
| PCManFM-Qt | 2.5.0-1.1 | Qt 6.12.1 |
| COSMIC Files | 1.12.0-1.1 | libcosmic (git be7937d) |

## Cómo se mide
- Todo dentro de la misma jaula (`bwrap`), con un HOME inventado, sin red y sin indexadores, y un KWin propio sin pantalla. Ventana forzada a 1280x800, escala 1.
- Vista en filas con nombre, tamaño y fecha; ocultos sin mostrar; lo demás como viene. `XDG_CURRENT_DESKTOP=KDE`.
- Se mira desde fuera: capturas seguidas (`CaptureArea`, unos 3 ms cada una). **Ventana**: primera imagen que no es el escritorio vacío. **Nombres**: desde cuándo los nombres visibles quedan como al final. **Terminado**: desde cuándo la ventana entera queda como al final. Acaba tras 1,5 s sin cambios.
- Antes de contar, cada programa se abre y cierra dos veces. Caché de disco caliente. El orden rota en cada ronda y se espera a que el resto del PC esté por debajo del 10 %. **Ninguna ejecución salió marcada como ruidosa ni con error.**
- CPU: la de todos los procesos de la jaula salvo KWin, incluido el 1,5 s de cola. PSS: la de los procesos que aparecen al abrir el programa.
- Las imágenes elegidas se revisaron a ojo en la primera ronda o en la calibración; el resto de rondas, solo por sus cifras.

## Arranque: de nada a la carpeta personal (12 cosas)
| Programa | Ventana (ms) | Nombres (ms) | Terminado (ms) | CPU (s) | PSS (MB) | Rondas |
|---|---|---|---|---|---|---|
| Blodo | 49.7 [48.4-56.6] | 49.7 [48.4-56.6] | 49.7 [48.4-56.6] | 0.08 [0.06-0.08] | 40.9 [40.8-42.9] | 10 |
| Dolphin | 144 [139-149] | 158 [154-166] | 534 [486-550] | 0.48 [0.41-0.5] | 107 [98.8-108] | 10 |
| Nautilus | 181 [170-191] | 235 [222-245] | 335 [328-342] | 0.29 [0.26-0.32] | 77.8 [76.9-89.3] | 10 |
| Thunar | 185 [176-195] | 206 [196-224] | 327 [314-342] | 0.33 [0.3-0.35] | 39.5 [39.2-39.7] | 10 |
| Nemo | 343 [331-380] | 395 [362-434] | 474 [459-502] | 0.56 [0.55-0.64] | 46.4 [46.0-47.1] | 10 |
| PCManFM-Qt | 115 [111-136] | 115 [111-136] | 339 [319-352] | 0.2 [0.17-0.23] | 46.1 [42.2-46.2] | 10 |
| COSMIC Files | 170 [166-176] | 170 [166-176] | 179 [172-192] | 0.22 [0.2-0.23] | 64.8 [64.4-65.0] | 10 |

## Enter en 3.000 ficheros, sin pausa (la cifra comparable)
La tecla que llega a la carpeta y Enter van seguidos.

| Programa | Nombres (ms) | Terminado (ms) | CPU (s) | PSS (MB) | Rondas |
|---|---|---|---|---|---|
| Blodo | 10.0 [9.5-11.1] | 10.0 [9.5-11.1] | 0.04 [0.02-0.05] | 45.5 [41.1-45.9] | 10 |
| Dolphin | 102 [96.3-109] | 155 [153-159] | 0.23 [0.22-0.24] | 70.0 [69.6-71.8] | 10 |
| Nautilus | 291 [280-308] | 291 [280-308] | 0.35 [0.34-0.38] | 109 [106-112] | 10 |
| Thunar | 123 [122-132] | 188 [185-209] | 0.59 [0.57-0.64] | 49.2 [49.1-50.1] | 10 |
| Nemo | 189 [185-191] | 237 [234-267] | 0.69 [0.65-0.73] | 52.2 [51.7-53.3] | 10 |
| PCManFM-Qt | 386 [374-395] | 388 [378-398] | 1.07 [1.03-1.11] | 58.7 [54.9-58.9] | 10 |
| COSMIC Files | 243 [238-253] | 243 [238-253] | 0.32 [0.29-0.34] | 78.1 [73.3-79.3] | 10 |

## Enter en 100.000 ficheros, sin pausa (la cifra comparable)
| Programa | Nombres (ms) | Terminado (ms) | CPU (s) | PSS (MB) | Rondas |
|---|---|---|---|---|---|
| Blodo | 55.0 [52.0-57.7] | 68.1 [67.0-71.3] | 0.26 [0.25-0.27] | 51.9 [50.8-52.0] | 6 |
| Dolphin | 1151 [1123-1246] | 1269 [1189-1324] | 2.24 [2.21-2.41] | 185 [181-185] | 6 |
| Nautilus | 3709 [3548-4085] | 3709 [3548-4085] | 4.57 [4.4-4.86] | 252 [252-253] | 6 |
| Thunar | 2146 [2120-2359] | 2566 [2536-2794] | 16.0 [15.6-17.1] | 400 [400-401] | 6 |
| Nemo | 13272 [12412-14478] | 17723 [16750-19339] | 22.8 [21.7-24.7] | 249 [241-265] | 6 |
| PCManFM-Qt | 8358 [8178-8638] | 8363 [8183-8638] | 20.2 [20.1-20.3] | 475 [471-476] | 6 |
| COSMIC Files | 6887 [6874-8507] | 6887 [6874-8507] | 8.04 [8-8.61] | 280 [280-281] | 6 |

## Enter con pausa de 0,6 s: **Blodo ya había leído la carpeta por adelantado**
Blodo lee la carpeta en cuanto el cursor llega a ella. Con esta pausa la tenía leída antes de Enter, y ese trabajo **no está ni en su tiempo ni en su CPU**. Es una función real suya, pero estas dos tablas **no sirven para comparar la lectura**.

### 3.000 ficheros
| Programa | Nombres (ms) | Terminado (ms) | CPU (s) | PSS (MB) | Rondas |
|---|---|---|---|---|---|
| Blodo | 8.25 [7.9-9.1] | 8.25 [7.9-9.1] | 0.04 [0.03-0.05] | 39.2 [33.3-42.8] | 10 |
| Dolphin | 104 [101-107] | 155 [153-159] | 0.23 [0.22-0.24] | 69.9 [69.5-71.6] | 10 |
| Nautilus | 292 [287-307] | 292 [287-307] | 0.36 [0.36-0.37] | 104 [101-107] | 10 |
| Thunar | 123 [119-130] | 186 [182-192] | 0.58 [0.56-0.63] | 48.5 [46.0-49.8] | 10 |
| Nemo | 189 [181-194] | 1231 [1208-1250] | 0.71 [0.7-0.74] | 51.4 [48.2-52.0] | 10 |
| PCManFM-Qt | 315 [310-333] | 318 [314-337] | 1.08 [1.05-1.56] | 58.7 [53.8-59.7] | 10 |
| COSMIC Files | 247 [240-273] | 247 [240-273] | 0.33 [0.3-0.35] | 71.8 [68.0-74.9] | 10 |

### 100.000 ficheros
| Programa | Nombres (ms) | Terminado (ms) | CPU (s) | PSS (MB) | Rondas |
|---|---|---|---|---|---|
| Blodo | 7.5 [7.3-9] | 7.5 [7.3-9] | 0.32 [0.29-0.33] | 55.3 [50.7-58.6] | 6 |
| Dolphin | 1168 [1147-1259] | 1292 [1205-1336] | 2.34 [2.29-2.47] | 187 [185-187] | 6 |
| Nautilus | 3824 [3660-4006] | 3824 [3660-4006] | 4.69 [4.47-4.87] | 253 [248-259] | 6 |
| Thunar | 2244 [2203-2368] | 2719 [2677-2857] | 16.2 [15.6-16.8] | 424 [400-428] | 6 |
| Nemo | 13450 [13186-13916] | 17273 [13383-17613] | 22.5 [22.2-22.6] | 239 [229-249] | 6 |
| PCManFM-Qt | 7995 [7785-8089] | 7999 [7789-8093] | 19.8 [19.7-20.0] | 475 [472-477] | 6 |
| COSMIC Files | 7018 [6977-7198] | 7018 [6977-7198] | 8.21 [8.13-8.38] | 280 [278-281] | 6 |

## Con los 100.000 ya abiertos
Estas cifras no dependen de la lectura adelantada. Vienen de las mismas ejecuciones que la tabla anterior.

### Tecla Fin
| Programa | Nombres (ms) | Terminado (ms) | Rondas |
|---|---|---|---|
| Blodo | 7.2 [6.6-8.8] | 7.2 [6.6-8.8] | 6 |
| Dolphin | 121 [120-123] | 221 [218-227] | 6 |
| Nautilus | 3695 [3472-3877] | 3695 [3472-3877] | 6 |
| Thunar | 238 [221-240] | 238 [221-240] | 6 |
| Nemo | 226 [218-246] | 226 [218-246] | 6 |
| PCManFM-Qt | 16.3 [15.2-20.2] | 457 [454-478] | 6 |
| COSMIC Files | 385 [357-397] | 385 [357-397] | 6 |

### Rueda del ratón: 3 s a 60 muescas por segundo
Imágenes distintas como las vería una pantalla de 60 Hz. **Cada programa avanza una distancia distinta por muesca.**

| Programa | Imágenes/s | Mayor parón (ms) | CPU (s) | Rondas |
|---|---|---|---|---|
| Blodo | 60.0 [59.7-60.0] | 20.5 [19.0-21.0] | 0.2 [0.19-0.22] | 6 |
| Dolphin | 60.0 [60.0-60.0] | 20.0 [19.0-21.0] | 0.58 [0.53-0.63] | 6 |
| Nautilus | 59.0 [50.0-60.0] | 26.0 [22.0-40.0] | 1.05 [0.82-1.19] | 6 |
| Thunar | 54.6 [52.7-55.7] | 30.5 [29.0-34.0] | 1.87 [1.8-1.96] | 6 |
| Nemo | 59.7 [51.7-59.7] | 23.5 [21.0-31.0] | 1.75 [1.69-1.86] | 6 |
| PCManFM-Qt | 50.0 [49.7-50.0] | 24.0 [23.0-28.0] | 0.66 [0.63-0.68] | 6 |
| COSMIC Files | 2.85 [2.3-3.3] | 442 [379-583] | 3.08 [3.05-3.08] | 6 |

### Sin tocar nada: CPU en 5 s
| Programa | Recién cargado (s) | 30 s después (s) | Rondas |
|---|---|---|---|
| Blodo | 0 [0-0.03] | 0 [0-0.01] (n=3) | 6 |
| Dolphin | 0.01 [0-0.01] | 0 [0-0] (n=3) | 6 |
| Nautilus | 0 [0-0] | 0 [0-0.01] (n=3) | 6 |
| Thunar | 0.07 [0.07-0.09] | 0 [0-0.01] (n=3) | 6 |
| Nemo | 0.07 [0.07-0.08] | 0 [0-0] (n=3) | 6 |
| PCManFM-Qt | 4.97 [4.95-5] | 0 [0-0.01] (n=3) | 6 |
| COSMIC Files | 0 [0-0.01] | 0.01 [0-0.01] (n=3) | 6 |

## Comprobación del método (una ejecución de arranque)
| Programa | Desde fuera | Lo que dice el programa |
|---|---|---|
| Blodo | 51,3 ms desde `exec` | 41,7 ms hasta el primer fotograma, con su reloj, que empieza después |
| Dolphin | 455 ms (terminado) | último envío a los 450 ms |
| Nautilus | 184 / 235 / 329 ms | envíos a los 179 / 231 / 325 ms |

Lo visto desde fuera es el envío del programa más 4-5 ms. No se comprobó con los demás.

## Dónde gana, empata y pierde Blodo (solo en lo medido)
- **Gana**: arranque (unas 3 veces antes que el siguiente hasta terminar), Enter en 3.000 (10 ms frente a 102 de Dolphin), Enter en 100.000 (55 ms frente a 1,15 s), tecla Fin con 100.000.
- **Igual**: rueda (Blodo y Dolphin llegan a 60; Nemo y Nautilus casi), reposo (todos a cero pasados 30 s).
- **Pierde**: memoria en el arranque: Thunar usa algo menos (39,5 MB frente a 40,9). En las demás pruebas medidas no queda por detrás de ninguno.

## Cifras con reparos
- **enter3k y enter100k**: ver arriba. Usar now3k y now100k.
- **Nemo, 3.000 con pausa**: «terminado» sale en 1,2 s y sin pausa en 0,24 s, por la barra de estado que cambia tarde. No sé por qué depende de la pausa.
- **PCManFM-Qt recién cargado**: casi un núcleo entero durante unos 20-30 s en un hilo suyo, y luego cero. No encontré causa en la jaula, pero no pude trazarlo.
- **COSMIC Files con la rueda** (3 imágenes/s): usa la GPU dentro de la jaula, así que no parece culpa de ella; no está comprobado fuera.
- **PCManFM-Qt**: la carpeta se elige con un clic, no con la flecha.
- **Nemo**: los nombres cambian de sitio mientras carga; «nombres» es cuando ya no se mueven, no cuando aparece el primero.
- Sin red, sin bus del sistema y sin FUSE de gvfs en la jaula. Ningún arranque pasó de 1 s, así que no se buscaron esperas.

## Sin medir
Búsqueda, pegar y mandar a la papelera 10.000, pegar 1 GB, fotos con miniaturas y comprimidos. Hay código para todo menos los comprimidos, pero **no está probado**.
