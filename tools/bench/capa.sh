#!/bin/bash
# capa.sh: the cage and the programs, unpacked into $BENCH_W without installing anything and with their signatures checked.
# These are the steps that were taken by hand on the first computer; the script as a whole has not been run yet.
set -e
W=${BENCH_W:-$HOME/.cache/blodo-bench}; O=$W/otros; J=$W/jaula; U=$O/capa/usr
PKGS=${PKGS:-nautilus thunar tumbler nemo pcmanfm-qt cosmic-files dolphin}
mkdir -p "$O"/{db/sync,cache,gnupg,work} "$U" "$O/capa/etc"; chmod 700 "$O/gnupg"; touch "$O/pacman.log"
cp /var/lib/pacman/sync/*.db "$O/db/sync/"; cp /var/lib/pacman/sync/*.db.sig "$O/db/sync/" 2>/dev/null || true; cp -r /var/lib/pacman/local "$O/db/"
for f in pubring.gpg pubring.kbx trustdb.gpg tofu.db gpg.conf; do cp "/etc/pacman.d/gnupg/$f" "$O/gnupg/" 2>/dev/null || true; done
fakeroot pacman -S -w --noconfirm --disable-sandbox --dbpath "$O/db" --cachedir "$O/cache" --logfile "$O/pacman.log" --gpgdir "$O/gnupg" $PKGS
for p in "$O"/cache/*.pkg.tar.zst; do
    gpg --homedir "$O/gnupg" --no-permission-warning --lock-never --status-fd 1 --verify "$p.sig" "$p" 2>/dev/null | grep -qE 'TRUST_(FULLY|ULTIMATE)' || { echo "not verified: $p"; exit 1; }
    bsdtar -xpf "$p" -C "$O/capa" usr
    bsdtar -xpf "$p" -C "$O/capa" etc/xdg 2>/dev/null || true
done
rm -rf "$O/capa/etc/xdg/autostart"
# No indexer: the services that would start one are left out.
for f in "$U"/share/dbus-1/services/*{LocalSearch3,Tracker}*.service; do [ -e "$f" ] && rm "$f"; done
# What the install scripts of the packages would do, in the private layer only.
(cd /usr && find share/mime -type d) | while read -r d; do mkdir -p "$U/$d"; done
mkdir -p "$U/lib/gdk-pixbuf-2.0/2.10.0" "$U/share/applications" "$U/share/glib-2.0/schemas" "$U/lib/gio/modules"
bwrap --unshare-user --ro-bind / / --overlay-src /usr --overlay "$U" "$O/work" /usr --dev /dev --tmpfs /tmp --proc /proc sh -c '
glib-compile-schemas /usr/share/glib-2.0/schemas; gio-querymodules /usr/lib/gio/modules; update-mime-database /usr/share/mime
gdk-pixbuf-query-loaders --update-cache; update-desktop-database /usr/share/applications
for t in /usr/share/icons/*/; do [ -f "$t/index.theme" ] && gtk4-update-icon-cache -q -f -t "$t" 2>/dev/null; done; true'
# Inside, user 1000 is called demo.
awk -F: 'BEGIN{OFS=":"} $3==1000{print "demo","x",1000,1000,"demo","/home/demo","/usr/bin/bash"; next} {print}' /etc/passwd > "$O/capa/etc/passwd"
sed "s/\b$(id -un)\b/demo/g" /etc/group > "$O/capa/etc/group"
mkdir -p "$J"/{usr,etc,sys,dev,proc,tmp,run/udev,run/user/1000,opt,var/tmp,out,home/demo}
ln -sfn usr/bin "$J/bin"; ln -sfn usr/bin "$J/sbin"; ln -sfn usr/lib "$J/lib"; ln -sfn usr/lib "$J/lib64"
