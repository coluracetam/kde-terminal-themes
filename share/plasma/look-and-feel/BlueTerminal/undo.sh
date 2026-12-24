#!/bin/sh
# Goes back to Breeze Dark and the default fonts. Give a picture's path to set the wallpaper too.
plasma-apply-lookandfeel -a org.kde.breezedark.desktop
config="${XDG_CONFIG_HOME:-$HOME/.config}"
for file in "$config/kdeglobals" "$config/kdedefaults/kdeglobals"; do
    for key in font fixed menuFont toolBarFont smallestReadableFont; do
        kwriteconfig6 --notify --file "$file" --group General --key "$key" --delete
    done
    kwriteconfig6 --notify --file "$file" --group WM --key activeFont --delete
done
[ -z "$1" ] || plasma-apply-wallpaperimage "$1"
