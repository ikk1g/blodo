#!/bin/sh
# Inside its own mounts: small disks that only this script can see.
set -e
W=/dev/shm/prueba-discos; P=$PRUEBAS/bin/optest; mkdir -p $W/chico $W/cerrado $W/casa
mount -t tmpfs -o size=2m none $W/chico
mount -t tmpfs -o size=64m none $W/cerrado
mkdir -p $W/cerrado/mio $W/casa/doc/dentro; echo hola > $W/cerrado/mio/nota.txt; mkdir $W/cerrado/mio/carpeta; echo x > $W/cerrado/mio/carpeta/x
head -c 1500000 /dev/urandom > $W/casa/doc/a; head -c 1500000 /dev/urandom > $W/casa/doc/dentro/b; echo 1 > $W/casa/suelto
chmod 555 $W/cerrado
# From here on without any powers, as the user.
exec unshare -U --map-user=1000 --map-group=1000 sh -c '
cd '$W'; own='$W'/casa/.local/share/Trash
echo "--- no cabe: copiar y mover"
'$P' $own copy - $PWD/chico $PWD/casa/doc
'$P' $own move - $PWD/chico $PWD/casa/doc
ls chico; ls casa/doc
echo "--- lo que cabe se mueve a otro disco y vuelve"
'$P' $own move undo $PWD/chico $PWD/casa/suelto $PWD/casa/doc/a
ls chico casa casa/doc
echo "--- tirar en un disco sin permiso para papelera: va a la del usuario"
'$P' $own trash - - $PWD/cerrado/mio/nota.txt $PWD/cerrado/mio/carpeta
ls -A cerrado cerrado/mio; ls -A $own/files $own/info; cat $own/info/nota.txt.trashinfo
echo "--- recuperar desde esa papelera al otro disco"
'$P' $own restore - - $own/files/nota.txt $own/files/carpeta
ls -A cerrado/mio cerrado/mio/carpeta; ls -A $own/files $own/info
echo "--- tirar y deshacer"
'$P' $own trash undo - $PWD/cerrado/mio/nota.txt
ls -A cerrado/mio $own/files $own/info
echo "--- una carpeta donde no se puede quitar nada no se copia para luego fallar"
chmod 555 cerrado/mio
'$P' $own trash - - $PWD/cerrado/mio/nota.txt
'$P' $own move - $PWD/casa $PWD/cerrado/mio/nota.txt
ls -A cerrado/mio casa $own/files $own/info; chmod 755 cerrado/mio
echo "--- el disco se llena a mitad: la papelera del disco chico no puede ni escribir la nota"
head -c 1900000 /dev/urandom > chico/lleno; dd if=/dev/zero of=chico/relleno bs=4k 2>/dev/null; echo resto > chico/pequeno 2>/dev/null || true
'$P' $own trash - - $PWD/chico/lleno; ls -A chico chico/.Trash-1000/files chico/.Trash-1000/info 2>&1
'
