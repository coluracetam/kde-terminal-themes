# KDE themes

Themes for the whole KDE Plasma desktop, each with its own colors, shapes and wallpaper. **Green Terminal** and **Blue Terminal** are the desktop versions of Green Terminal and Night Sky from [dark-themes](https://github.com/coluracetam/dark-themes), a set of themes for Claude Code.

### Headland Light and Headland Dark

A light and dark pair inspired by macOS: soft surfaces, round colored buttons and one coast by day and by night. With a [menu bar and dock](#menu-bar-and-dock).

![Headland Light: a text editor and a terminal between a menu bar and a dock, over layered hills in blue and peach under a pale sun](previews/HeadlandLight/fullscreenpreview.jpg)

![Headland Dark: the same desktop in graphite, with the hills in deep blue and violet under a low moon](previews/HeadlandDark/fullscreenpreview.jpg)

### Night Train

Carriage green with brass trim, serif window titles and warm lamplight around the active window.

![Night Train: a text editor and a terminal over a wallpaper of a lit steam train crossing a viaduct by moonlight](previews/NightTrain/fullscreenpreview.jpg)

### Green Terminal

![Green Terminal: a text editor and a terminal over a wallpaper of a moon and hills drawn in green characters](previews/GreenTerminal/fullscreenpreview.jpg)

### Afterglow

Dark plum glass inspired by macOS, with a lit rim, round buttons and rings of evening light. The panel and popups are see-through. With a [menu bar and dock](#menu-bar-and-dock).

![Afterglow: a text editor and a terminal between a menu bar and a dock, over nested rings of glass from violet through coral to gold](previews/Afterglow/fullscreenpreview.jpg)

### Frost

Cool gray-blue with round corners. The panel and popups are see-through and blur what is behind them.

![Frost: a text editor and a terminal over a wallpaper of broken ice, mountains and northern lights](previews/Frost/fullscreenpreview.jpg)

### Blue Terminal

![Blue Terminal: the same desktop in blue, with a crescent moon and more stars](previews/BlueTerminal/fullscreenpreview.jpg)

### Mission Control

Charcoal with cut corners, amber lamps and cyan readouts, like the consoles in a control room.

![Mission Control: a text editor and a terminal beside a planet drawn in amber dots, with orbits and a scale around it](previews/MissionControl/fullscreenpreview.jpg)

<!-- Adding a theme? Give it a heading, a line about it and its picture, like the ones here. -->

### Block Party

Loud flat colors on plum, with thick outlines and hard shadows.

![Block Party: a text editor and a terminal over a wallpaper of a street party with colored houses, flags and a food truck](previews/BlockParty/fullscreenpreview.jpg)

## What's in each theme

| Part | What it does |
| --- | --- |
| Colors | One palette for every app, with text you can read on every surface |
| Plasma style | The shape of the panel and popups |
| Layout | A menu bar and a dock, only in the themes that say so, and only if you ask for it |
| Window frames | Title bars, buttons, borders and shadows |
| Fonts | Hack for everything in the terminal themes, Hack for code only in the others |
| Wallpaper | Drawn for the theme, at 3840 × 2160 |
| Konsole | A color scheme and a profile |
| Kate and KWrite | A syntax theme, which they choose by themselves when their color theme is set to automatic |

Icons and the cursor stay Breeze. The lock screen and login screen are not themed.

## Requirements

- KDE Plasma 6. Made and tested on Plasma 6.8.
- The Hack font: `ttf-hack` on Arch, `fonts-hack` on Debian and Ubuntu.
- The Noto fonts, for Night Train, Frost, Mission Control and Block Party: `noto-fonts` on Arch, `fonts-noto-core` on Debian and Ubuntu.
- The Adwaita Sans font, for the themes with a dock: `adwaita-fonts` on Arch, `fonts-adwaita-sans` on Debian and Ubuntu.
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

For another theme, put its name without the space in both lines, such as `BlueTerminal`. The wallpaper has its own command because Plasma keeps a wallpaper you have already set.

For Konsole, choose the profile with the theme's name in its settings.

If window titles keep their old font after the first switch, log out and back in.

### Menu bar and dock

Some themes come with a layout as well: a menu bar on top, a dock at the bottom, and window buttons on the left. Without it they work with the panels you have.

The layout **replaces your panels**, so save them first. Then ask for it with `--resetLayout`, putting the theme's name in place of `THEME`:

```sh
mkdir -p ~/panels-before
cp ~/.config/plasma-org.kde.plasma.desktop-appletsrc ~/.config/plasmashellrc ~/panels-before/
plasma-apply-lookandfeel -a THEME --resetLayout
```

To get your old panels back:

```sh
systemctl --user stop plasma-plasmashell
cp ~/panels-before/* ~/.config/
systemctl --user start plasma-plasmashell
```

## Go back

Plasma keeps a theme's fonts when you switch to one that doesn't set any, so each theme comes with a script that goes back to Breeze and the default fonts:

```sh
sh ~/.local/share/plasma/look-and-feel/GreenTerminal/undo.sh
```

Add the path of a picture to set your wallpaper as well. To delete the themes afterwards, run `./install.sh --remove`.

## Change or add a theme

Everything in `share` is written by `build.py`. The terminal palettes are at the top of that file, so for another color add an entry to `THEMES` there. A theme with its own shapes and wallpaper, or a light and dark pair, is a file in `themes`. After a change, run:

```sh
python3 build.py
./install.sh
```

It needs Python 3.9 or later, `rsvg-convert`, ImageMagick 7 and the Hack font.

## License

[MIT](LICENSE)
