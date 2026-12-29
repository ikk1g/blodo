# Ronda final: todas las mejoras juntas

Medida el 29 de diciembre de 2026 en un portátil con AMD Ryzen 5 5600H (gráfica Radeon Vega integrada), 16 GB, Omarchy (Linux 7.3.10-6-omarchy) y Hyprland 0.57.2.

`./medir.sh PRUEBA RONDAS PROGRAMA...` (ver `medir.py`). Los resultados están en `csv/`; tiempos en ms, CPU en s y memoria en MB.

## Versiones

| Programa | Versión |
| --- | --- |
| blodo | 5f9c6fd (Blood 0.0.26, con PGO; wgpu-native 29.0.1.1 de `tools/wgpu.sh`) |
| blodo-main | 10e5567 (Blood 0.0.25, con PGO; wgpu-native oficial) |
| flea | 0.6.1-1 |
| maia | 0.8.1 |
| strata | 1.5.1 |
| openxplorer | 2.1.11 |
| folio | 0.8.7-1 |

## Qué esperan los guiones

No son autónomos: se ejecutan desde `~/.cache/explorer-medidas/obra/final/`, y dentro de `~/.cache/explorer-medidas` usan:

| Ruta | Contenido |
| --- | --- |
| `obra/arboles/final/` | árbol de blodo compilado (binario `blodo` y `app/assets`) |
| `obra/arboles/thumbs-main/` | lo mismo para blodo-main |
| `obra/final-wgpu/` | wgpu-native de `tools/wgpu.sh --prefix` |
| `apps/{maia,strata,openx}/` | esos programas desempaquetados (rutas exactas en `bench.py`) |
| `data/{normal,d100k,media,tree}/` | carpetas de las pruebas |
| `seed/`, `seedg/` | HOME de partida de cada programa (`seedg` para vídeos) |
| `run/`, `obra/semillas/`, `obra/capturas/` | trabajo y capturas |
| `obra/turno`, `obra/cerrojo` | cerrojos para medir en exclusiva |

flea y folio son los instalados en `/usr/bin`. Hacen falta además Hyprland (`hyprctl`), bwrap, `dbus-run-session`, grim, tesseract, ImageMagick y `/usr/bin/python3`.
