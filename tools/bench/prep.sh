#!/bin/bash
# prep.sh rows|photos: inside the cage, the settings of every program: list with name, size and date, or icons with thumbnails.
set -e
mode=$1; C=$HOME/.config
mkdir -p $C/explorer $C/pcmanfm-qt/default $C/cosmic/com.system76.CosmicFiles/v1 $HOME/.local/share/dolphin/view_properties/global
printf '[Basic Settings]\nIndexing-Enabled=false\n' > $C/baloofilerc
if [ $mode = rows ]; then dview=1; blodo=; nauti=list-view; nemo=list-view; thunar=ThunarDetailsView; pc=detailed; cosmic=List
else dview=0; blodo='view = grid'; nauti=icon-view; nemo=icon-view; thunar=ThunarIconView; pc=thumbnail; cosmic=Grid; fi
printf 'theme = dark\nlanguage = en\n%s\n' "$blodo" > $C/explorer/settings.conf
printf '[Dolphin]\nVersion=4\nViewMode=%s\nPreviewsShown=true\n' $dview > $HOME/.local/share/dolphin/view_properties/global/.directory
printf '[General]\nGlobalViewProps=true\nRememberOpenedTabs=false\n\n[IconsMode]\nPreviewSize=128\n' > $C/dolphinrc
printf '[FolderView]\nMode=%s\nThumbnailIconSize=128\nShowHidden=false\n' $pc > $C/pcmanfm-qt/default/settings.conf
printf '(folders_first: true, icon_sizes: (list: 100, grid: 200), military_time: false, show_hidden: false, view: %s)' $cosmic > $C/cosmic/com.system76.CosmicFiles/v1/tab
gsettings set org.gnome.nautilus.preferences default-folder-viewer $nauti
gsettings set org.nemo.preferences default-folder-viewer $nemo
if [ $mode = photos ]; then
    gsettings set org.gnome.nautilus.icon-view default-zoom-level medium
    gsettings set org.nemo.icon-view default-zoom-level larger
    # Nemo leaves alone anything over 1 MiB: the photographs are about 3.
    gsettings set org.nemo.preferences thumbnail-limit 104857600
fi
xfconf-query -c thunar -p /last-view -n -t string -s $thunar
xfconf-query -c thunar -p /last-icon-view-zoom-level -n -t string -s THUNAR_ZOOM_LEVEL_200_PERCENT
xfconf-query -c thunar -p /misc-thumbnail-mode -n -t string -s THUNAR_THUMBNAIL_MODE_ALWAYS 2>/dev/null || true
