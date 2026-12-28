# Banco de pruebas: Blodo frente a otros gestores

Mide desde fuera, por capturas, cada programa dentro de una jaula (`bwrap`) con su propio KWin sin pantalla y un HOME inventado. Los resultados del primer equipo están en [COMPARATIVA.md](COMPARATIVA.md) y en `datos/`.

## Qué necesita instalado
`bubblewrap` (con espacios de usuario sin privilegios), `kwin`, `dbus`, `python`, `python-gobject`, `python-pillow`, `python-numpy`, `fakeroot`, `gnupg`, `libarchive`, los gestores de `capa.sh` (no se instalan: se desempaquetan), Blood 0.0.25 y wgpu-native en `~/.local/wgpu-native` para Blodo. Ark, si se miden comprimidos.

## Cómo se ejecuta
```sh
tools/build.sh                      # deja ./blodo
tools/bench/capa.sh                 # una vez: jaula y gestores, en ~/.cache/blodo-bench
systemd-inhibit --what=idle:sleep tools/bench/rondas.sh
```
Una prueba suelta, con las imágenes para mirarlas:
```sh
cd tools/bench; J=~/.cache/blodo-bench/jaula/home/demo
python3 datos.py $J home p3k
CALIB=1 ./run.sh rows now3k 1 blodo dolphin nautilus thunar nemo pcmanfm-qt cosmic
./sheets.sh now3k done pair          # hojas de contacto en ~/.cache/blodo-bench/log/sheets
python3 resumen.py ~/.cache/blodo-bench/jaula/out/now3k.csv
python3 datos.py $J rm p3k
```
`BENCH_W` cambia la carpeta de trabajo y `BLODO` el binario medido. `datos.py` no deja menos de 4 GB libres. Mientras mide, el equipo tiene que estar quieto y enchufado.

## Estado
- Calibradas y contadas: `start`, `enter3k`, `enter100k`, `now3k`, `now100k`.
- Escritas y **sin probar**: `search`, `paste10k` (incluye la papelera), `big`, `photos`. Comprimidos: sin escribir (partir de `tools/tests/extraer_medir.py`).
- En el primer equipo se ejecutaron con otra disposición de carpetas; las rutas de `run.sh`, `jaula.sh`, `sheets.sh` y `datos.py` se adaptaron después, y `capa.sh` y `rondas.sh` juntan pasos dados a mano. **Esta versión no se ha ejecutado.**

## Qué depende del equipo
- **Compositor**: ninguno del escritorio. Usa `kwin_wayland --virtual` dentro de la jaula, así que da igual Hyprland o Plasma; pero `kwin` tiene que estar en `/usr` o en la capa (añadirlo a `PKGS` no está probado).
- **Resolución**: pantalla virtual de 1360x880 a escala 1 y ventana forzada a 1280x800. No depende del monitor.
- **Posiciones**: el clic de PCManFM-Qt está en `keys.py` (500, 198) y los rectángulos de la columna de nombres en `rects.py`. Cambian con versiones, fuentes o temas: calibrar antes de contar y mirar las hojas.
- **Fuentes y ajustes de `/etc`**: la jaula usa los del equipo.
- **GPU**: comprobar con la prueba `diag` que Blodo, Nautilus y COSMIC usan la tarjeta, sobre todo con dos gráficas.
- **Versiones**: `capa.sh` baja las de la base de datos de pacman del equipo; no serán las de la tabla.
