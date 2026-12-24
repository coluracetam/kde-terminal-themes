# KDE terminal themes

Two dark themes that make the whole KDE Plasma desktop look like an old terminal: **Green Terminal** and **Blue Terminal**. They are the desktop versions of Green Terminal and Night Sky from [dark-themes](https://github.com/coluracetam/dark-themes), a set of themes for Claude Code.

### Green Terminal

![Green Terminal: a text editor and a terminal over a wallpaper of a moon and hills drawn in green characters](previews/GreenTerminal/fullscreenpreview.jpg)

### Blue Terminal

![Blue Terminal: the same desktop in blue, with a crescent moon and more stars](previews/BlueTerminal/fullscreenpreview.jpg)

## What's in each theme

| Part | Look |
| --- | --- |
| Colors | Near-black surfaces, one main hue, and selected items in reverse video |
| Plasma style | Square panel and popups with a one pixel edge |
| Window frames | Terminal-style buttons, and a soft glow around the active window |
| Fonts | Hack for everything, at 10 points |
| Wallpaper | A moon and hills drawn in terminal characters, at 3840 × 2160 |
| Konsole | A color scheme and a profile |
| Kate and KWrite | A syntax theme, which they choose by themselves when their color theme is set to automatic |

Icons and the cursor stay Breeze. The lock screen and login screen are not themed.

## Requirements

- KDE Plasma 6. Made and tested on Plasma 6.8.
- The Hack font: `ttf-hack` on Arch, `fonts-hack` on Debian and Ubuntu.
- Aurorae, for the window frames. Some distributions package it separately, as `aurorae`.

## Install

```sh
git clone https://github.com/coluracetam/kde-terminal-themes.git
cd kde-terminal-themes
./install.sh
```

This copies the themes into `~/.local/share` for your user only. It does not change your desktop.

## Use

Choose a theme in **System Settings**, under **Global Theme**, or from a shell:

```sh
plasma-apply-lookandfeel -a GreenTerminal
plasma-apply-wallpaperimage ~/.local/share/wallpapers/GreenTerminal
```

For the blue one, use `BlueTerminal` in both lines. The wallpaper has its own command because Plasma keeps a wallpaper you have already set.

For Konsole, choose the Green Terminal or Blue Terminal profile in its settings.

If window titles keep their old font after the first switch, log out and back in.

## Go back

Plasma keeps a theme's fonts when you switch to one that doesn't set any, so each theme comes with a script that goes back to Breeze Dark and the default fonts:

```sh
sh ~/.local/share/plasma/look-and-feel/GreenTerminal/undo.sh
```

Add the path of a picture to set your wallpaper as well. To delete both themes afterwards, run `./install.sh --remove`.

## Change or add a theme

Everything in `share` is written by `build.py` from the palettes at the top of that file. Edit one, or add an entry to `THEMES` for another color, then run:

```sh
python3 build.py
./install.sh
```

It needs Python 3.9 or later, `rsvg-convert`, ImageMagick 7 and the Hack font.

## License

[MIT](LICENSE)
