#!/bin/sh
# KDE restores something of ours whose name has a hash and a percent sign. The address is written as KDE wants it.
W=/dev/shm/prueba-papeleras; P=$PRUEBAS/bin/optest
rm -rf $W; mkdir -p "$W/casa/Mis cosas ñ" $W/cache
export HOME=$W/casa XDG_DATA_HOME=$W/casa/.local/share XDG_CACHE_HOME=$W/cache XDG_CONFIG_HOME=$W/casa/.config QT_QPA_PLATFORM=offscreen
unset DISPLAY WAYLAND_DISPLAY
D="$HOME/Mis cosas ñ"; echo tres > "$D/nuestro ü #1 50%.txt"
$P $XDG_DATA_HOME/Trash trash - - "$D/nuestro ü #1 50%.txt"
timeout 15 ktrash6 --restore "trash:/0-nuestro%20%C3%BC%20%231%2050%25.txt" 2>&1 | head -3
ls "$D"; cat "$D"/*; ls -A $XDG_DATA_HOME/Trash/files $XDG_DATA_HOME/Trash/info
