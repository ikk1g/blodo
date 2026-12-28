#!/bin/bash
# jaula.sh COMMAND...: runs COMMAND in the cage, with its own session bus. BUS=otro.conf uses another bus configuration.
W=${BENCH_W:-$HOME/.cache/blodo-bench}; O=$W/otros
exec bwrap --unshare-user --unshare-pid --unshare-ipc --unshare-net --unshare-uts --die-with-parent --new-session --clearenv \
    --bind "$W/jaula" / \
    --overlay-src /usr --overlay-src "$O/capa/usr" --ro-overlay /usr \
    --overlay-src /etc --overlay-src "$O/capa/etc" --ro-overlay /etc \
    --ro-bind /sys /sys --ro-bind /run/udev /run/udev \
    --dev-bind /dev /dev --tmpfs /dev/shm --proc /proc --tmpfs /tmp --perms 0700 --tmpfs /run/user/1000 \
    --ro-bind "$HOME/.local/wgpu-native" "$HOME/.local/wgpu-native" \
    --setenv HOME /home/demo --setenv USER demo --setenv LOGNAME demo --setenv PATH /usr/bin --setenv SHELL /usr/bin/bash \
    --setenv XDG_RUNTIME_DIR /run/user/1000 --setenv LANG en_US.UTF-8 --setenv XDG_DATA_DIRS /usr/local/share:/usr/share \
    --setenv XDG_CURRENT_DESKTOP KDE --setenv XDG_SESSION_TYPE wayland --setenv KDE_SESSION_VERSION 6 \
    --chdir /home/demo -- dbus-run-session ${BUS:+--config-file="$BUS"} -- "$@"
