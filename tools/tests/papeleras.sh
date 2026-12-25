#!/bin/sh
# Our trash against those of GLib and KDE, in a made-up home of its own. Runs inside a private bus.
W=/dev/shm/prueba-papeleras; P=$PRUEBAS/bin/optest
rm -rf $W; mkdir -p "$W/casa/Mis cosas ñ" $W/cache
export HOME=$W/casa XDG_DATA_HOME=$W/casa/.local/share XDG_CACHE_HOME=$W/cache XDG_CONFIG_HOME=$W/casa/.config QT_QPA_PLATFORM=offscreen
unset DISPLAY WAYLAND_DISPLAY
own=$XDG_DATA_HOME/Trash; D="$HOME/Mis cosas ñ"
echo uno > "$D/de gio 100%.txt"; echo dos > "$D/de kde.txt"; echo tres > "$D/nuestro ü #1.txt"; mkdir "$D/carpeta nuestra"; echo c > "$D/carpeta nuestra/c"
gio trash "$D/de gio 100%.txt" && echo "gio: tirado"
timeout 15 kioclient --noninteractive move "file://$D/de kde.txt" trash:/ 2>&1 | grep -v "^$" | head -3
$P $own trash - - "$D/nuestro ü #1.txt" "$D/carpeta nuestra"
echo "--- notas"; for f in $own/info/*; do echo "[$(basename "$f")]"; cat "$f"; echo; done
echo "--- lo que ve KDE"; timeout 15 kioclient --noninteractive ls trash:/ 2>&1 | head
echo "--- KDE recupera lo nuestro"
timeout 15 ktrash6 --help 2>&1 | grep -i -- "--restore" | head -2
timeout 15 ktrash6 --restore "trash:/0-nuestro%20%C3%BC%20%231.txt" || exit 1
timeout 15 ktrash6 --restore "trash:/0-carpeta%20nuestra" || exit 1
ls -R "$D"
echo "--- nosotros recuperamos lo suyo"
$P $own restore - - "$own/files/de gio 100%.txt" "$own/files/de kde.txt"
ls "$D"; cat "$D/de gio 100%.txt" "$D/de kde.txt"; ls -A $own/files $own/info
[ "$(cat "$D/nuestro ü #1.txt")" = tres ] && [ "$(cat "$D/carpeta nuestra/c")" = c ] &&
    [ "$(cat "$D/de gio 100%.txt")" = uno ] && [ "$(cat "$D/de kde.txt")" = dos ] &&
    [ -z "$(ls -A "$own/files")" ] && [ -z "$(ls -A "$own/info")" ]
