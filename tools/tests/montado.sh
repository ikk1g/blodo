#!/bin/sh
# Another disk mounted inside a folder that is in the trash: emptying must leave it alone. In its own mounts.
set -e
W=/dev/shm/prueba-montado; P=$PRUEBAS/bin/optest; own=$W/casa/Trash; mkdir -p $own/files/caja/otro/disco $own/files/caja/dentro $own/info $W/fuera
echo '[Trash Info]' > $own/info/caja.trashinfo
echo a > $own/files/caja/a; echo b > $own/files/caja/dentro/b; echo no > $W/fuera/no
ln -s $W/fuera $own/files/caja/dentro/enlace
mount -t tmpfs -o size=2m none $own/files/caja/otro/disco
mkdir $own/files/caja/otro/disco/fotos; echo mia > $own/files/caja/otro/disco/fotos/mia
$P $own erase - - $own/files/caja
echo "queda:"; find $own $W/fuera | sort
echo "--- al desmontar se puede"
umount $own/files/caja/otro/disco
$P $own erase - - $own/files/caja
find $own $W/fuera | sort
echo "--- algo que no es de la papelera"
$P $own erase - - $W/fuera $W/fuera/no
ls $W/fuera
