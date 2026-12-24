#!/bin/sh
# Copies the themes into your own data folder, or takes them out again with --remove.
set -eu

from="$(cd "$(dirname "$0")" && pwd)/share"
to="${XDG_DATA_HOME:-$HOME/.local/share}"
themes="$(ls "$from/plasma/look-and-feel")"

case "${1:-}" in
"")
    mkdir -p "$to"
    cp -R "$from/." "$to/"
    echo "Installed:" $themes
    echo "To turn one on, for example GreenTerminal:"
    echo "  plasma-apply-lookandfeel -a GreenTerminal"
    echo "  plasma-apply-wallpaperimage \"$to/wallpapers/GreenTerminal\""
    ;;
--remove)
    # Only what this repository ships; anything you added to those folders stays.
    cd "$from"
    find . -type f | while read -r file; do rm -f "${to:?}/${file:?}"; done
    for theme in $themes; do
        find . -depth -type d -path "*/$theme*" | while read -r folder; do rmdir "${to:?}/${folder:?}" 2>/dev/null || true; done
    done
    echo "Removed:" $themes
    ;;
*)
    echo "Usage: $0 [--remove]" >&2
    exit 2
    ;;
esac
