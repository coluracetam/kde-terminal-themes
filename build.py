#!/usr/bin/env python3
"""Builds the KDE Plasma themes: Green Terminal and Blue Terminal from here, the others from themes/.

The two terminal palettes are the `terminal` and `night-sky` entries of coluracetam/dark-themes
(hooks/themes.ts), with surfaces at that mod's default `darker` depth (hooks/depth.ts).

A file in themes/ has a THEME like the entries below, or a list of them called THEMES, with a
SHAPE for the frames, and a wallpaper(k, width, height) that returns an SVG. `k` holds
everything in this module.

Usage: python3 build.py            writes ./share, laid out like ~/.local/share
"""
import json
import math
import multiprocessing
import random
import runpy
import shutil
import subprocess
from pathlib import Path
from types import SimpleNamespace

import shapes

HERE = Path(__file__).resolve().parent
OUT = HERE / "share"
MONO = "Hack"

# --- Palette -----------------------------------------------------------------

KEPT = [0.3, 0.4, 0.48, 0.56]  # the `darker` depth, for a palette that names no `darker` surfaces

THEMES = [
    {
        "ID": "GreenTerminal", "NAME": "Green Terminal", "HUE": "Phosphor green",
        "surfaces": ["#0a140c", "#0e1a11", "#122015", "#16261a"],
        "TEXT": "#74e08e", "TEXT2": "#58bd72", "MUTED": "#48a05f",
        "ACCENT": "#3fd873", "DANGER": "#e0705f", "SUCCESS": "#7fd47f", "WARNING": "#d9b44a", "PRO": "#5fc9b0", "CONFLICT": "#d98f4a",
        "BRIGHT": "#e9ffee", "FUNCTION": "#a4efb6", "TINT": 0.10,
        # Text on a selection, which is a block of the accent.
        "ON_ACCENT": {"Inactive": "#0a3318", "Link": "#06343a", "Negative": "#5a1207", "Neutral": "#433000", "Positive": "#04391a"},
        # Terminal colors 1 to 6, by role. There is no blue here, so blue is the teal.
        "ANSI": ["DANGER", "ACCENT", "WARNING", "PRO", "CONFLICT", "SUCCESS"],
        # Named for the IBM 3278 terminal.
        "SCENE": {
            "seed": 3278, "stars": 170, "moon": (0.735, 0.27, 0.135), "light": (-0.62, -0.45, 0.64),
            "ridges": [(0.63, 0.050, 1.4, 0.3), (0.715, 0.060, 2.1, 2.0), (0.80, 0.055, 1.7, 4.4), (0.90, 0.045, 2.6, 1.1)],
        },
    },
    {
        "ID": "BlueTerminal", "NAME": "Blue Terminal", "HUE": "Night sky blue",
        "darker": ["#060a18", "#0a1022", "#0e152b", "#121b35"],
        "TEXT": "#9fc8fa", "TEXT2": "#7fa8de", "MUTED": "#6e90c4",
        "ACCENT": "#5aa2ff", "DANGER": "#e57a7a", "SUCCESS": "#7cc4a0", "WARNING": "#dcb866", "PRO": "#a79bf0", "CONFLICT": "#d99a63",
        "BRIGHT": "#eef5ff", "FUNCTION": "#c6defc", "TINT": 0.08,
        "ON_ACCENT": {"Inactive": "#0b2145", "Link": "#1d0f5e", "Negative": "#4d0a0a", "Neutral": "#3a2600", "Positive": "#032f1b"},
        # Cyan is halfway between the accent and the green.
        "ANSI": ["DANGER", "SUCCESS", "WARNING", "ACCENT", "PRO", "#6bb3d0"],
        # Named for the IBM 3279, the color model. More stars, as Night Sky has behind its page.
        "SCENE": {
            "seed": 3279, "stars": 430, "moon": (0.70, 0.25, 0.125), "light": (0.88, -0.36, -0.12),
            "ridges": [(0.71, 0.040, 1.2, 3.6), (0.775, 0.055, 1.9, 0.6), (0.85, 0.050, 1.5, 2.4), (0.925, 0.035, 2.3, 5.0)],
        },
    },
]


for file in sorted((HERE / "themes").glob("*.py")):
    module = runpy.run_path(str(file))
    THEMES += [one | {"wallpaper": module["wallpaper"]} for one in module.get("THEMES") or [module["THEME"]]]

# What a theme gets if it doesn't say otherwise: the terminal look.
DEFAULTS = {
    "FONT": MONO, "TITLE_FONT": MONO, "TITLE_WEIGHT": 400, "ALIGN": "Center",
    "ABOUT": "", "SHAPE": None, "PICTURE": "png",
    # Selected items, and the text on them. ALT is how far their second color leans toward the page.
    "SELECT": "ACCENT", "ON": "PAGE", "ALT": 0.10,
    "ICONS": "breeze-dark", "BLACK": None, "WHITE": "TEXT",      # BLACK and WHITE are the terminal's.
    # Title bar buttons, and a top bar with a dock. Plasma uses these only when asked for the theme's layout too.
    "LEFT": "M", "RIGHT": "IAX", "DOCK": False,
    "BAR_FILL": "PANEL", "BAR_INK": "TEXT", "BAR_FILL_DIM": "CARD", "BAR_INK_DIM": "MUTED",
    # Window frame, in pixels: room for the shadow, the title and the space around it, and the borders.
    # At its normal border size KWin makes SIDE and FOOT at least 4 and at most 6.
    "PAD": 22, "TITLE": 20, "EDGE_Y": 4, "EDGE_X": 6, "BUTTON": 18, "GAP": 4, "SIDE": 1, "FOOT": 1,
}


def rgb(hex_):
    return tuple(int(hex_[i:i + 2], 16) for i in (1, 3, 5))


def to_hex(values):
    return "#" + "".join(f"{max(0, min(255, round(v))):02x}" for v in values)


def mix(a, b, t):
    return to_hex(x + (y - x) * t for x, y in zip(rgb(a), rgb(b)))


def csv(hex_):
    return ",".join(map(str, rgb(hex_)))


def use(theme):
    """Makes one theme's values the module's own; everything below reads them from there."""
    values = DEFAULTS | {key: value for key, value in theme.items() if key.isupper()}
    page, card, panel, menu = theme.get("darker") or (
        to_hex(c * k for c in rgb(s)) for s, k in zip(theme["surfaces"], KEPT))
    values |= {
        "PAGE": page, "CARD": card, "PANEL": panel, "MENU": menu,
        "LINE": mix(page, theme["ACCENT"], 0.5),        # frame around the active window and popups
        "LINE_DIM": mix(page, theme["ACCENT"], 0.22),   # frame around everything else
        "BAR": values["TITLE"] + 2 * values["EDGE_Y"],
    }
    for key in ("SELECT", "ON", "WHITE", "BAR_FILL", "BAR_INK", "BAR_FILL_DIM", "BAR_INK_DIM"):
        values[key] = values.get(values[key], values[key])
    globals().update(values)


def font(size, family=MONO, weight=400):
    """Qt 6's full form; with fewer fields Qt reads 400 on its old scale and sets everything bold."""
    return f"{family},{size},-1,5,{weight},0,0,0,0,0,0,0,0,0,0,1"


def write(path, text):
    path = OUT / path
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text)


def write_json(path, data):
    write(path, json.dumps(data, indent=4, ensure_ascii=False) + "\n")


def plugin(structure, description, category="", **extra):
    return {
        "KPackageStructure": structure,
        "KPlugin": {
            "Authors": [{"Name": "coluracetam"}],
            "Category": category,
            "Description": description,
            "EnabledByDefault": True,
            "Id": ID,
            "License": "MIT",
            "Name": NAME,
            "Version": "1.0",
            "Website": "https://github.com/coluracetam/kde-terminal-themes",
        },
        **extra,
    }


# --- Color scheme ------------------------------------------------------------

def color_group(background, alternate):
    return {
        "BackgroundAlternate": alternate,
        "BackgroundNormal": background,
        "DecorationFocus": ACCENT,
        "DecorationHover": ACCENT,
        "ForegroundActive": ACCENT,
        "ForegroundInactive": MUTED,
        "ForegroundLink": PRO,
        "ForegroundNegative": DANGER,
        "ForegroundNeutral": WARNING,
        "ForegroundNormal": TEXT,
        "ForegroundPositive": SUCCESS,
        "ForegroundVisited": TEXT2,
    }


def color_groups():
    return {
        "Button": color_group(MENU, mix(MENU, ACCENT, TINT)),
        "Complementary": color_group(PAGE, CARD),
        "Header": color_group(PANEL, CARD),
        "Header][Inactive": color_group(CARD, PANEL),
        # Reverse video, as a terminal marks selected text.
        "Selection": {
            "BackgroundAlternate": mix(SELECT, PAGE, ALT),
            "BackgroundNormal": SELECT,
            "DecorationFocus": ACCENT,
            "DecorationHover": ACCENT,
            "ForegroundActive": ON,
            "ForegroundInactive": ON_ACCENT["Inactive"],
            "ForegroundLink": ON_ACCENT["Link"],
            "ForegroundNegative": ON_ACCENT["Negative"],
            "ForegroundNeutral": ON_ACCENT["Neutral"],
            "ForegroundNormal": ON,
            "ForegroundPositive": ON_ACCENT["Positive"],
            "ForegroundVisited": ON_ACCENT["Inactive"],
        },
        "Tooltip": color_group(MENU, PANEL),
        "View": color_group(PAGE, CARD),
        "Window": color_group(CARD, PANEL),
    }

def color_scheme():
    lines = [
        "[ColorEffects:Disabled]", f"Color={csv(PANEL)}", "ColorAmount=0", "ColorEffect=0",
        "ContrastAmount=0.55", "ContrastEffect=1", "IntensityAmount=0", "IntensityEffect=0", "",
        "[ColorEffects:Inactive]", "ChangeSelectionColor=true", f"Color={csv(MUTED)}", "ColorAmount=0.025",
        "ColorEffect=2", "ContrastAmount=0.1", "ContrastEffect=2", "Enable=false", "IntensityAmount=0",
        "IntensityEffect=0", "",
    ]
    for group, colors in color_groups().items():
        lines.append(f"[Colors:{group}]")
        lines += [f"{key}={csv(value)}" for key, value in colors.items()]
        lines.append("")
    lines += [
        "[General]", f"ColorScheme={ID}", f"Name={NAME}", "shadeSortColumn=true", "",
        "[KDE]", "contrast=4", "",
        "[WM]", f"activeBackground={csv(BAR_FILL)}", f"activeBlend={csv(BAR_INK)}", f"activeForeground={csv(BAR_INK)}",
        f"inactiveBackground={csv(BAR_FILL_DIM)}", f"inactiveBlend={csv(BAR_INK_DIM)}", f"inactiveForeground={csv(BAR_INK_DIM)}", "",
    ]
    write(f"color-schemes/{ID}.colors", "\n".join(lines))


# --- Frames shared by the Plasma style and the window decoration --------------

def gradients(prefix, color, strength, size):
    """A shadow's falloff: one linear gradient per side and one radial for corners."""
    steps = [(i / 6, strength * (1 - i / 6) ** 2) for i in range(7)]
    stops = "".join(f'<stop offset="{at:.3f}" stop-color="{color}" stop-opacity="{a:.4f}"/>' for at, a in steps)
    ways = {"t": (0, size, 0, 0), "b": (0, 0, 0, size), "l": (size, 0, 0, 0), "r": (0, 0, size, 0)}
    out = [
        f'<linearGradient id="{prefix}-{k}" gradientUnits="userSpaceOnUse" x1="{a}" y1="{b}" x2="{c}" y2="{d}">{stops}</linearGradient>'
        for k, (a, b, c, d) in ways.items()
    ]
    corners = {"tl": (size, size), "tr": (0, size), "bl": (size, 0), "br": (0, 0)}
    out += [
        f'<radialGradient id="{prefix}-{k}" gradientUnits="userSpaceOnUse" cx="{x}" cy="{y}" r="{size}">{stops}</radialGradient>'
        for k, (x, y) in corners.items()
    ]
    return "".join(out)


def rect(x, y, w, h, style, **attrs):
    extra = "".join(f' {k.rstrip("_").replace("_", "-")}="{v}"' for k, v in attrs.items())
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" {style}{extra}/>'


def group(id_, x, y, inner):
    return f'<g id="{id_}" transform="translate({x},{y})">{inner}</g>'


# --- Plasma style ------------------------------------------------------------

def stylesheet():
    return f"""<style type="text/css" id="current-color-scheme">
.ColorScheme-Text {{ color:{TEXT}; stop-color:{TEXT}; }}
.ColorScheme-Background {{ color:{CARD}; stop-color:{CARD}; }}
.ColorScheme-Highlight {{ color:{ACCENT}; stop-color:{ACCENT}; }}
</style>"""
FILL = 'class="ColorScheme-Background" style="fill:currentColor"'
EDGE = 'class="ColorScheme-Highlight" style="fill:currentColor;fill-opacity:0.45"'
CLEAR = 'fill="#000" fill-opacity="0"'


def plasma_frame(margin, shadow=14, shadow_strength=0.55, inset=0):
    """A square popup or panel with a one pixel phosphor edge."""
    b, m = 6, 32                       # border and middle sizes
    parts = []

    def slices(prefix, ox, oy, draw):
        for name, x, y, w, h in (
            ("topleft", 0, 0, b, b), ("top", b, 0, m, b), ("topright", b + m, 0, b, b),
            ("left", 0, b, b, m), ("center", b, b, m, m), ("right", b + m, b, b, m),
            ("bottomleft", 0, b + m, b, b), ("bottom", b, b + m, m, b), ("bottomright", b + m, b + m, b, b),
        ):
            parts.append(group(prefix + name, ox + x, oy + y, draw(name, w, h)))

    def face(name, w, h):
        out = rect(0, 0, w, h, FILL)
        if "top" in name:
            out += rect(0, 0, w, 1, EDGE)
        if "bottom" in name:
            out += rect(0, h - 1, w, 1, EDGE)
        top, bottom = (1 if "top" in name else 0), (1 if "bottom" in name else 0)
        if "left" in name:
            out += rect(0, top, 1, h - top - bottom, EDGE)
        if "right" in name:
            out += rect(w - 1, top, 1, h - top - bottom, EDGE)
        return out

    slices("", 0, 0, face)
    slices("mask-", 60, 0, lambda name, w, h: rect(0, 0, w, h, 'fill="#000"'))

    s = shadow
    ox, oy = 120, 0
    keys = {"top": "t", "bottom": "b", "left": "l", "right": "r",
            "topleft": "tl", "topright": "tr", "bottomleft": "bl", "bottomright": "br"}
    for name, x, y, w, h in (
        ("topleft", 0, 0, s, s), ("top", s, 0, m, s), ("topright", s + m, 0, s, s),
        ("left", 0, s, s, m), ("right", s + m, s, s, m),
        ("bottomleft", 0, s + m, s, s), ("bottom", s, s + m, m, s), ("bottomright", s + m, s + m, s, s),
    ):
        parts.append(group(f"shadow-{name}", ox + x, oy + y, rect(0, 0, w, h, f'fill="url(#dark-{keys[name]})"')))
    parts.append(group("shadow-center", ox + s, oy + s, rect(0, 0, m, m, CLEAR)))

    # Sizes only: Plasma reads the width or height of these and never paints them.
    y = 90
    for side in ("top", "bottom"):
        parts.append(rect(0, y, 4, margin, CLEAR, id=f"hint-{side}-margin"))
        parts.append(rect(20, y, 4, max(inset, 1e-8), CLEAR, id=f"hint-{side}-inset"))
        parts.append(rect(40, y, 4, s, CLEAR, id=f"shadow-hint-{side}-margin"))
        parts.append(rect(60, y, 4, s, CLEAR, id=f"shadow-hint-{side}-inset"))
        y += 30
    for side in ("left", "right"):
        parts.append(rect(0, y, margin, 4, CLEAR, id=f"hint-{side}-margin"))
        parts.append(rect(20, y, max(inset, 1e-8), 4, CLEAR, id=f"hint-{side}-inset"))
        parts.append(rect(40, y, s, 4, CLEAR, id=f"shadow-hint-{side}-margin"))
        parts.append(rect(60, y, s, 4, CLEAR, id=f"shadow-hint-{side}-inset"))
        y += 10
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="220" height="180" viewBox="0 0 220 180">'
            f'<defs>{stylesheet()}{gradients("dark", "#000000", shadow_strength, s)}</defs>{"".join(parts)}</svg>\n')


def paint(color, opacity=1):
    """A theme's color by name. The names Plasma knows follow the color scheme in use."""
    known = {"CARD": "Background", "ACCENT": "Highlight", "TEXT": "Text"}.get(color)
    if known:
        return f'class="ColorScheme-{known}" style="fill:currentColor;fill-opacity:{opacity:g}"'
    return f'fill="{globals().get(color, color)}" fill-opacity="{opacity:g}"'


def corners_of(corner):
    """One corner for all four, or one for each."""
    return corner if isinstance(corner, dict) else dict.fromkeys(shapes.CORNERS, corner)


def brackets(name, paint_):
    """Lines that a theme draws at the corners only, and how far they run along the sides."""
    size, lines = SHAPE.get("bracket", (0, []))
    return size, [(near, far, paint_(color, opacity)) for near, far, color, opacity in lines] if name in shapes.CORNERS else []


def glossy(rows, name):
    """A frame's lines for one tile. A line with a second opacity fades to it from top to bottom."""
    out = []
    for at, (near, far, color, opacity, *foot) in enumerate(rows):
        if foot and name in ("left", "right"):
            out.append((near, far, f'fill="url(#gloss-{at})"'))
        else:
            out.append((near, far, paint(color, foot[0] if foot and "bottom" in name else opacity)))
    return out


def glosses(rows):
    return "".join(
        f'<linearGradient id="gloss-{at}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{globals().get(color, color)}" stop-opacity="{top}"/>'
        f'<stop offset="1" stop-color="{globals().get(color, color)}" stop-opacity="{foot[0]}"/></linearGradient>'
        for at, (_, _, color, top, *foot) in enumerate(rows) if foot)


def shaped_frame(margin, solid=False, corner="corner"):
    """A popup or panel drawn from the theme's SHAPE."""
    corners = corners_of(SHAPE.get(corner, SHAPE["corner"]))
    lines = SHAPE["popup"]
    b, m = max([size for _, size in corners.values()] + [far for _, far, *_ in lines] + [6, brackets("", paint)[0]]), 32
    parts = []

    def nine(prefix, x, y, edge, draw):
        for name in ("topleft", "top", "topright", "left", "center", "right", "bottomleft", "bottom", "bottomright"):
            w, h = (edge if "left" in name or "right" in name else m), (edge if "top" in name or "bottom" in name else m)
            at = (0 if "left" in name else edge + m if "right" in name else edge, 0 if "top" in name else edge + m if "bottom" in name else edge)
            parts.append(group(prefix + name, x + at[0], y + at[1], rect(0, 0, w, h, CLEAR) + draw(name, w, h)))

    face = paint("CARD", 1 if solid else SHAPE.get("opacity", 1))
    nine("", 0, 0, b, lambda name, w, h: shapes.tile(name, corners, w, h, face, glossy(lines, name) + brackets(name, paint)[1]))
    nine("mask-", 100, 0, b, lambda name, w, h: shapes.tile(name, corners, w, h, 'fill="#000"', []))

    how, s, *more = SHAPE.get("panel_shadow" if corner == "panel_corner" else "popup_shadow", SHAPE["popup_shadow"])
    if how == "soft":
        curve = max(size for _, size in corners.values())
        defs = shapes.falloff("dark", "#000000", more[0], s, curve, SHAPE.get("opacity", 1) < 1)
        side, end = s, s + curve
        draw = lambda name, w, h: rect(0, 0, w, h, f'fill="url(#dark-{name})"') if name != "center" else ""
    else:
        # Long tiles, because KWin blurs the ends of one it stretches, and more so the shorter it is.
        defs, side, end, ink, m = "", s, 2 * s, paint(more[0]), 512
        draw = lambda name, w, h: {
            "right": lambda: rect(0, 0, s, h, ink), "bottom": lambda: rect(0, 0, w, s, ink),
            "bottomright": lambda: rect(s, 0, s, 2 * s, ink) + rect(0, s, s, s, ink),
        }.get(name, str)()
    left, x, y = 700, 700, 0
    for name, w, h in (("topleft", end, end), ("top", m, side), ("topright", end, end), ("left", side, m), ("center", m, m),
                       ("right", side, m), ("bottomleft", end, end), ("bottom", m, side), ("bottomright", end, end)):
        parts.append(group(f"shadow-{name}", x, y, rect(0, 0, w, h, CLEAR) + draw(name, w, h)))
        x, y = (left, y + end + m) if name in ("topright", "right") else (x + end + m, y)

    for at, where in enumerate(("top", "bottom", "left", "right")):
        size = lambda length: (4, length) if at < 2 else (length, 4)
        for column, (name, length) in enumerate((("hint-{}-margin", margin), ("hint-{}-inset", 1e-8), ("shadow-hint-{}-margin", s), ("shadow-hint-{}-inset", s),
                                                 ("thick-hint-{}-margin", margin + 4))):
            parts.append(rect(400 + column * 40, at * 40, *size(length), CLEAR, id=name.format(where)))
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="1300" height="600" viewBox="0 0 1300 600">'
            f'<defs>{stylesheet()}{defs}{glosses(lines)}</defs>{"".join(parts)}</svg>\n')


def task_frames():
    """What Plasma draws behind an icon in the dock: a soft tile, and a small bar under a running app."""
    b, m, gap, parts = 12, 32, 4, []       # The tile keeps `gap` clear of the edges.
    looks = {  # state: (tile, its opacity, bar, its opacity)
        "normal": ("TEXT", 0, "TEXT", 0.45), "focus": ("TEXT", 0.12, "TEXT", 0.95), "hover": ("TEXT", 0.17, "TEXT", 0),
        "minimized": ("TEXT", 0, "TEXT", 0.28), "attention": ("WARNING", 0.35, "WARNING", 1),
    }
    for at, (state, (tone, much, bar, strength)) in enumerate(looks.items()):
        for name in ("topleft", "top", "topright", "left", "center", "right", "bottomleft", "bottom", "bottomright"):
            w, h = (b if "left" in name or "right" in name else m), (b if "top" in name or "bottom" in name else m)
            x, y = (0 if "left" in name else b + m if "right" in name else b), (0 if "top" in name else b + m if "bottom" in name else b)
            tile = shapes.tile(name, corners_of(("round", b - gap)), w - gap if w == b else w, h - gap if h == b else h, paint(tone, much), []) if much else ""
            inner = rect(0, 0, w, h, CLEAR) + f'<g transform="translate({gap if "left" in name else 0},{gap if "top" in name else 0})">{tile}</g>'
            if name == "bottom" and strength:
                inner += rect(12, 4, 8, 3, paint(bar, strength), rx=1.5)
            parts.append(group(f"{state}-{name}", at * 60 + x, y, inner))
        parts.append(rect(at * 60, 60, 4, 4, CLEAR, id=f"{state}-hint-stretch-borders"))
        for row, side in enumerate(("top", "bottom", "left", "right")):
            parts.append(rect(at * 60, 70 + row * 12, 6, 6, CLEAR, id=f"{state}-hint-{side}-margin"))
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="300" height="120" viewBox="0 0 300 120">'
            f'<defs>{stylesheet()}</defs>{"".join(parts)}</svg>\n')


def panel_frame():
    """The panel also names the wider margins Plasma uses for a thick bar."""
    thick = "".join([
        rect(100, 90, 4, 8, CLEAR, id="thick-hint-top-margin"), rect(100, 120, 4, 8, CLEAR, id="thick-hint-bottom-margin"),
        rect(100, 150, 8, 4, CLEAR, id="thick-hint-left-margin"), rect(100, 160, 8, 4, CLEAR, id="thick-hint-right-margin"),
    ])
    return plasma_frame(4).replace("</svg>", thick + "</svg>")


def plasma_style():
    base = f"plasma/desktoptheme/{ID}"
    clear = bool(SHAPE) and SHAPE.get("opacity", 1) < 1
    write_json(f"{base}/metadata.json", plugin("Plasma/Theme", ABOUT or f"{HUE}, square and thinly lined", "Plasma Theme", **{"X-Plasma-API": "5.0"}))
    write(f"{base}/plasmarc", f"[Wallpaper]\ndefaultWallpaperTheme={ID}\ndefaultFileSuffix=.{PICTURE}\ndefaultWidth=3840\ndefaultHeight=2160\n\n[AdaptiveTransparency]\nenabled={str(clear).lower()}\n"
          + ("\n[BlurBehindEffect]\nenabled=true\n" if clear else "")
          + ("\n[ContrastEffect]\nenabled=true\ncontrast={}\nintensity={}\nsaturation={}\n".format(*SHAPE["behind"]) if clear and "behind" in SHAPE else ""))
    if SHAPE:
        # `opaque/` is for a desktop without compositing.
        for where in ("", "solid/", *(["opaque/"] if clear else [])):
            for name, margin in (("dialogs/background", 6), ("widgets/tooltip", 6), ("widgets/background", 10), ("widgets/panel-background", 4)):
                write(f"{base}/{where}{name}.svg", shaped_frame(SHAPE["panel_margin"] if "panel" in name and "panel_margin" in SHAPE else margin + SHAPE.get("margin", 0), bool(where), "panel_corner" if "panel" in name else "corner"))
        if DOCK:
            write(f"{base}/widgets/tasks.svg", task_frames())
        return
    # `solid/` is what Plasma asks for when a panel is set to opaque.
    for where in ("", "solid/"):
        write(f"{base}/{where}dialogs/background.svg", plasma_frame(4))
        write(f"{base}/{where}widgets/tooltip.svg", plasma_frame(4))
        write(f"{base}/{where}widgets/background.svg", plasma_frame(8))
        write(f"{base}/{where}widgets/panel-background.svg", panel_frame())


# --- Window decoration -------------------------------------------------------

def deco_frame(prefix, fill, line, glow, ox):
    b, m = 1, 32
    left, top, side = PAD + b, PAD + BAR, PAD + b
    f = f'fill="{fill}"'
    ln = f'fill="{line}"'
    parts = []

    def shade(key, x, y, w, h):
        out = f'<g transform="translate({x},{y})">' + rect(0, 0, w, h, f'fill="url(#dark-{key})"')
        return out + (rect(0, 0, w, h, f'fill="url(#glow-{key})"') if glow else "") + "</g>"

    def put(name, x, y, w, h, inner):
        parts.append(group(f"{prefix}-{name}", ox + x, y, rect(0, 0, w, h, CLEAR) + inner))

    put("topleft", 0, 0, left, top,
        shade("tl", 0, 0, PAD, PAD) + shade("l", 0, PAD, PAD, BAR) + rect(PAD, PAD, b, BAR, ln))
    put("top", left, 0, m, top,
        shade("t", 0, 0, m, PAD) + rect(0, PAD, m, BAR, f) + rect(0, PAD, m, 1, ln) + rect(0, top - 1, m, 1, f'fill="{LINE_DIM}"'))
    put("topright", left + m, 0, side, top,
        shade("tr", b, 0, PAD, PAD) + shade("r", b, PAD, PAD, BAR) + rect(0, PAD, b, BAR, ln))
    put("left", 0, top, left, m, shade("l", 0, 0, PAD, m) + rect(PAD, 0, b, m, ln))
    put("center", left, top, m, m, rect(0, 0, m, m, f))
    put("right", left + m, top, side, m, shade("r", b, 0, PAD, m) + rect(0, 0, b, m, ln))
    put("bottomleft", 0, top + m, left, side, shade("bl", 0, b, PAD, PAD) + shade("l", 0, 0, PAD, b) + rect(PAD, 0, b, b, ln))
    put("bottom", left, top + m, m, side, shade("b", 0, b, m, PAD) + rect(0, 0, m, b, ln))
    put("bottomright", left + m, top + m, side, side, shade("br", b, b, PAD, PAD) + shade("r", b, 0, PAD, b) + rect(0, 0, b, b, ln))
    return "".join(parts)


def shaped_deco(prefix, active, ox, oy):
    """A window frame drawn from the theme's SHAPE. The shadow is part of the same tiles."""
    corners = corners_of(SHAPE["window_corner"] if "window_corner" in SHAPE else SHAPE["corner"])
    fill, rows = (BAR_FILL, SHAPE["window"]) if active else (BAR_FILL_DIM, SHAPE["window_dim"])
    plain = lambda color, opacity=1: f'fill="{globals().get(color, color)}" fill-opacity="{opacity:g}"'
    lines = [(near, far, plain(color, opacity)) for near, far, color, opacity in rows]
    curve, m = max(size for _, size in corners.values()), 32
    how, reach, *more = SHAPE["shadow"]
    drop = SHAPE.get("drop", 0)         # How far below the window its shadow falls. PAD has room for both.
    arm = brackets("", plain)[0]
    side = max(curve, SIDE, arm, reach if how == "hard" else 0)      # Wider than the border: the window covers the rest.
    foot = max(FOOT, curve, arm)
    parts = []
    for name in ("topleft", "top", "topright", "left", "center", "right", "bottomleft", "bottom", "bottomright"):
        up, down, west, east = "top" in name, "bottom" in name, "left" in name, "right" in name
        w, h = (side if west or east else m), (BAR if up else foot if down else m)
        dx, dy = (PAD if west else 0), (PAD if up else 0)
        full_w, full_h = w + (PAD if west or east else 0), h + (PAD if up or down else 0)
        out = rect(0, 0, full_w, full_h, CLEAR)
        if name != "center" and how == "soft":
            for shade in ("dark", "glow") if active and "glow" in SHAPE else ("dark",):
                shade_of = lambda key: f'fill="url(#{shade}-{key})"'
                full = f'fill="{"#000000" if shade == "dark" else globals()[SHAPE["glow"][0]]}" fill-opacity="{more[0] if shade == "dark" else SHAPE["glow"][1]}"'
                far, size = PAD - reach, reach + curve          # The shadow's own corner starts here,
                top, low = far + drop, h + drop                 # and these are its upper and lower edges.
                if (up or down) and (west or east):
                    x, y = (far if west else w - curve), (top if up else low - curve)
                    rest = full_h - top - size if up else low - curve
                    wide = full_w - PAD - curve if west else w - curve
                    out += f'<g transform="translate({x},{y})">{rect(0, 0, size, size, shade_of(name))}</g>'
                    out += f'<g transform="translate({far if west else w},{top + size if up else 0})">{rect(0, 0, reach, rest, shade_of("left" if west else "right"))}</g>' if rest > 0 else ""
                    out += f'<g transform="translate({PAD + curve if west else 0},{top if up else low})">{rect(0, 0, wide, reach, shade_of("top" if up else "bottom"))}</g>' if wide > 0 else ""
                    if down and drop:
                        out += rect(PAD + curve if west else 0, h, wide, drop, full) if wide > 0 else ""
                        start = max(0, h - curve)               # Behind the window's round corner, too.
                        out += rect(PAD if west else w - curve, start, curve, low - curve - start, full) if low - curve > start else ""
                else:
                    x, y = (far if west else w if east else 0), (top if up else low if down else 0)
                    out += rect(0, h, full_w, drop, full) if down and drop else ""
                    out += f'<g transform="translate({x},{y})">{rect(0, 0, full_w if up or down else reach, full_h if west or east else reach, shade_of(name))}</g>'
        elif name != "center":
            ink = plain(more[0] if active else more[1])
            if east:
                out += rect(w, dy + (reach if up else 0), reach, h + (reach if down else 0) - (reach if up else 0), ink)
            if down:
                out += rect(dx + (reach if west else 0), h, w - (reach if west else 0), reach, ink)
        face = plain(fill if up else SHAPE.get("body", fill))
        inner = shapes.tile(name, corners, w, h, face, lines + (brackets(name, plain)[1] if active else []))
        if up and "rule" in SHAPE:
            thick, color, opacity = SHAPE["rule"]
            inset = SIDE if west or east else 0
            inner += rect(inset if west else 0, BAR - thick, w - inset, thick, plain(color if active else "LINE_DIM", opacity))
        parts.append(group(f"{prefix}-{name}", ox + (PAD + side + m if east else 0 if west else PAD + side), oy + (0 if up else PAD + BAR + m if down else PAD + BAR),
                           out + f'<g transform="translate({dx},{dy})">{inner}</g>'))
    return "".join(parts)


def shaped_deco_svg():
    body = shaped_deco("decoration", True, 0, 0) + shaped_deco("decoration-inactive", False, 220, 0)
    for at, (name, fill) in enumerate((("maximized", BAR_FILL), ("maximized-inactive", BAR_FILL_DIM))):
        body += group(f"decoration-{name}-center", at * 40, 260, rect(0, 0, 32, 32, f'fill="{fill}"'))
    corners = corners_of(SHAPE["window_corner"] if "window_corner" in SHAPE else SHAPE["corner"])
    curve, defs = max(size for _, size in corners.values()), ""
    if SHAPE["shadow"][0] == "soft":
        defs = shapes.falloff("dark", "#000000", SHAPE["shadow"][2], SHAPE["shadow"][1], curve, False)
        if "glow" in SHAPE:
            defs += shapes.falloff("glow", globals()[SHAPE["glow"][0]], SHAPE["glow"][1], SHAPE["shadow"][1], curve, False)
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="440" height="300" viewBox="0 0 440 300"><defs>{defs}</defs>{body}</svg>\n'


def decoration_svg():
    body = deco_frame("decoration", PANEL, LINE, True, 0) + deco_frame("decoration-inactive", CARD, LINE_DIM, False, 120)
    body += group("decoration-maximized-center", 0, 160, rect(0, 0, 32, 32, f'fill="{PANEL}"'))
    body += group("decoration-maximized-inactive-center", 40, 160, rect(0, 0, 32, 32, f'fill="{CARD}"'))
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="240" height="200" viewBox="0 0 240 200"><defs>'
            f'{gradients("dark", "#000000", 0.6, PAD)}{gradients("glow", ACCENT, 0.16, PAD)}</defs>{body}</svg>\n')


# Glyphs on an 18 pixel button, drawn on half pixels so one pixel lines stay sharp.
GLYPHS = {
    "close": "M5.5 5.5L12.5 12.5M12.5 5.5L5.5 12.5",
    "maximize": "M5.5 5.5H12.5V12.5H5.5Z",
    "restore": "M7.5 7.5V4.5H13.5V10.5H10.5M4.5 7.5H10.5V13.5H4.5Z",
    "minimize": "M5 12.5H13",
    "alldesktops": "M7.5 7.5H10.5V10.5H7.5Z",
    "keepabove": "M5.5 11L9 7.5L12.5 11",
    "keepbelow": "M5.5 7.5L9 11L12.5 7.5",
    "shade": "M5 5.5H13M5 8.5H13",
    "help": "M6.5 7V5.5H11.5V8.5H9V10.5M9 12V13.5",
    "appmenu": "M5 5.5H13M5 9H13M5 12.5H13",
}


def shaped_button_svg(kind):
    """The theme says how each state looks: (glyph, face, edge), with None for nothing there."""
    parts = []
    states = ("active", "inactive", "hover", "hover-inactive", "pressed", "pressed-inactive", "deactivated", "deactivated-inactive")
    looks = SHAPE["buttons"](SimpleNamespace(**globals()), kind)
    for at, state in enumerate(states):
        ink, face, edge = looks[state] if state in looks else looks[state.removesuffix("-inactive")]
        out, corner, thick = rect(0, 0, BUTTON, BUTTON, CLEAR), SHAPE["button_corner"], SHAPE.get("button_line", 1)
        if face:
            out += f'<path d="{shapes.outline(corner, BUTTON, BUTTON)}" fill="{face}"/>'
        if edge:
            out += f'<path d="{shapes.outline(corner, BUTTON, BUTTON)}{shapes.outline(corner, BUTTON, BUTTON, thick)}" fill="{edge}" fill-rule="evenodd"/>'
        if ink:
            size = SHAPE.get("glyph_size", 1)
            shift = BUTTON / 2 - 9 * size
            place = f"translate({shift:g},{shift:g})" + (f" scale({size:g})" if size != 1 else "")
            out += f'<path transform="{place}" d="{SHAPE.get("glyphs", {}).get(kind, GLYPHS[kind])}" fill="none" stroke="{ink}" stroke-width="{SHAPE.get("glyph", 1.4)}" stroke-linecap="square"/>'
        parts.append(group(f"{state}-center", at * (BUTTON + 6), 0, out))
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="{8 * (BUTTON + 6)}" height="{BUTTON}" viewBox="0 0 {8 * (BUTTON + 6)} {BUTTON}">{"".join(parts)}</svg>\n'


def button_svg(kind):
    if SHAPE:
        return shaped_button_svg(kind)
    hot = DANGER if kind == "close" else ACCENT
    looks = {  # state: (glyph, block behind it)
        "active": (TEXT2, None), "inactive": (mix(CARD, MUTED, 0.75), None),
        "hover": (PAGE, hot), "hover-inactive": (PAGE, hot),
        "pressed": (PAGE, mix(hot, PAGE, 0.3)), "pressed-inactive": (PAGE, mix(hot, PAGE, 0.3)),
        "deactivated": (mix(PANEL, MUTED, 0.35), None), "deactivated-inactive": (mix(CARD, MUTED, 0.35), None),
    }
    parts = []
    for at, (state, (ink, block)) in enumerate(looks.items()):
        back = rect(0, 0, BUTTON, BUTTON, f'fill="{block}"' if block else CLEAR)
        parts.append(group(f"{state}-center", at * 24, 0, back + f'<path d="{GLYPHS[kind]}" fill="none" stroke="{ink}" stroke-width="1.4" stroke-linecap="square"/>'))
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="192" height="18" viewBox="0 0 192 18">{"".join(parts)}</svg>\n'


def window_decoration():
    base = f"aurorae/themes/{ID}"
    write(f"{base}/decoration.svg", shaped_deco_svg() if SHAPE else decoration_svg())
    about = ABOUT or f"{HUE} title bar with reverse video buttons"
    for kind in GLYPHS:
        write(f"{base}/{kind}.svg", button_svg(kind))
    write(f"{base}/metadata.desktop", f"""[Desktop Entry]
Name={NAME}
Comment={about}
X-KDE-PluginInfo-Author=coluracetam
X-KDE-PluginInfo-Name={ID}
X-KDE-PluginInfo-Version=1.0
X-KDE-PluginInfo-License=MIT
""")
    write_json(f"{base}/metadata.json", plugin("KWin/Aurorae", about))
    write(f"{base}/{ID}rc", f"""[General]
ActiveTextColor={csv(BAR_INK)},255
InactiveTextColor={csv(BAR_INK_DIM)},255
Animation=0
LeftButtons={LEFT}
RightButtons={RIGHT}
Shadow=true
TitleAlignment={ALIGN}
TitleVerticalAlignment=Center
UseTextShadow=false

[Layout]
BorderBottom={FOOT}
BorderLeft={SIDE}
BorderRight={SIDE}
ButtonHeight={BUTTON}
ButtonWidth={BUTTON}
ButtonMarginTop={(TITLE - BUTTON) // 2}
ButtonSpacing={GAP}
ExplicitButtonSpacer=8
PaddingBottom={PAD}
PaddingLeft={PAD}
PaddingRight={PAD}
PaddingTop={PAD}
TitleBorderLeft=8
TitleBorderRight=8
TitleEdgeBottom={EDGE_Y}
TitleEdgeBottomMaximized={EDGE_Y}
TitleEdgeLeft={EDGE_X}
TitleEdgeLeftMaximized={EDGE_X}
TitleEdgeRight={EDGE_X}
TitleEdgeRightMaximized={EDGE_X}
TitleEdgeTop={EDGE_Y}
TitleEdgeTopMaximized={EDGE_Y}
TitleHeight={TITLE}
""")


# --- Konsole -----------------------------------------------------------------

def konsole():
    ansi = [BLACK or mix(PAGE, MUTED, 0.35), *(globals().get(role, role) for role in ANSI), WHITE]
    lines = []

    def color(name, value):
        lines.extend([f"[{name}]", f"Color={csv(value)}", ""])

    for suffix, change in (("", lambda c: c), ("Faint", lambda c: mix(c, PAGE, 0.35)), ("Intense", lambda c: mix(c, BRIGHT, 0.3))):
        color(f"Background{suffix}", PAGE)
        color(f"Foreground{suffix}", change(TEXT))
        for at, value in enumerate(ansi):
            color(f"Color{at}{suffix}", MUTED if (at == 0 and suffix == "Intense") else change(value))
    lines += ["[General]", "Anchor=0.5,0.5", "Blur=false", "ColorRandomization=false", f"Description={NAME}", "FillStyle=Tile", "Opacity=1", "Wallpaper=", ""]
    write(f"konsole/{ID}.colorscheme", "\n".join(lines))
    write(f"konsole/{ID}.profile", f"""[Appearance]
ColorScheme={ID}
Font={font(11)}

[Cursor Options]
CursorShape=0
CustomCursorColor={csv(ACCENT)}
CustomCursorTextColor={csv(PAGE)}
UseCustomCursorColor=true

[General]
Name={NAME}
Parent=FALLBACK/
TerminalMargin=8

[Terminal Features]
BlinkingCursorEnabled=true
""")


# --- Kate and KWrite -----------------------------------------------------------

def editor():
    """Kate picks this by itself: its background equals the color scheme's page."""
    def style(color, **more):
        return {"text-color": color, "selected-text-color": mix(color, BRIGHT, 0.45), **more}

    accent, plain, soft, teal, amber, rust = style(ACCENT), style(TEXT), style(TEXT2), style(PRO), style(WARNING), style(CONFLICT)
    bold = {"bold": True}
    styles = {
        "Normal": plain, "Keyword": style(ACCENT, **bold), "Function": style(FUNCTION), "Variable": plain,
        "ControlFlow": style(ACCENT, **bold), "Operator": soft, "BuiltIn": teal, "Extension": teal, "Preprocessor": rust,
        "Attribute": teal, "Char": amber, "SpecialChar": rust, "String": amber, "VerbatimString": amber, "SpecialString": rust,
        "Import": accent, "DataType": teal, "DecVal": rust, "BaseN": rust, "Float": rust, "Constant": style(CONFLICT, **bold),
        "Comment": style(MUTED, italic=True), "Documentation": style(MUTED), "Annotation": soft, "CommentVar": soft,
        "RegionMarker": style(PRO, **{"background-color": PANEL}), "Information": amber, "Warning": style(WARNING), "Alert": style(DANGER, **bold),
        "Others": soft, "Error": style(DANGER, underline=True),
    }
    colors = {
        "BackgroundColor": PAGE, "CodeFolding": mix(PAGE, ACCENT, 0.18), "BracketMatching": mix(PAGE, ACCENT, 0.32), "CurrentLine": PANEL,
        "IconBorder": CARD, "IndentationLine": mix(PAGE, ACCENT, 0.16), "LineNumbers": mix(PAGE, MUTED, 0.7), "CurrentLineNumber": TEXT,
        "MarkBookmark": PRO, "MarkBreakpointActive": DANGER, "MarkBreakpointReached": WARNING, "MarkBreakpointDisabled": CONFLICT,
        "MarkExecution": MUTED, "MarkWarning": WARNING, "MarkError": DANGER, "ModifiedLines": WARNING, "SavedLines": SUCCESS,
        "ReplaceHighlight": mix(PAGE, DANGER, 0.4), "SearchHighlight": mix(PAGE, WARNING, 0.38), "Separator": LINE_DIM, "SpellChecking": DANGER,
        "TabMarker": mix(PAGE, ACCENT, 0.22), "TemplateBackground": CARD, "TemplatePlaceholder": MENU, "TemplateFocusedPlaceholder": mix(PAGE, ACCENT, 0.2),
        "TemplateReadOnlyPlaceholder": PANEL, "TextSelection": mix(PAGE, ACCENT, 0.3), "WordWrapMarker": LINE_DIM,
    }
    write_json(f"org.kde.syntax-highlighting/themes/{ID}.theme", {
        "metadata": {"copyright": ["SPDX-FileCopyrightText: coluracetam"], "license": "SPDX-License-Identifier: MIT", "name": NAME, "revision": 1},
        "editor-colors": colors, "text-styles": styles,
    })


# --- Wallpaper ---------------------------------------------------------------

def hills(width, height):
    """Hills and a moon drawn in terminal characters, over faint scanlines."""
    size = 26
    cell_w, cell_h = size * 0.602, 30
    cols, rows = math.ceil(width / cell_w), math.ceil(height / cell_h)
    rand = random.Random(SCENE["seed"])
    ramp = " .:-=+*#%@"
    tones = [mix(PAGE, ACCENT, t) for t in (0.12, 0.18, 0.25, 0.33, 0.42, 0.53, 0.66)]
    layers = [[[" "] * cols for _ in range(rows)] for _ in tones]

    def put(col, row, char, tone):
        if 0 <= col < cols and 0 <= row < rows:
            for layer in layers:
                layer[row][col] = " "
            layers[max(0, min(len(tones) - 1, tone))][row][col] = char

    for _ in range(SCENE["stars"]):
        row = int(rand.random() ** 1.3 * rows * 0.62)
        put(rand.randrange(cols), row, rand.choice("....··+*"), rand.choice((0, 1, 1, 2, 3)))

    x, y, reach = SCENE["moon"]
    mx, my, radius = cols * x, rows * y, rows * reach
    lx, ly, lz = SCENE["light"]
    aspect = cell_h / cell_w
    for row in range(rows):
        for col in range(cols):
            dx, dy = (col - mx) / aspect / radius, (row - my) / radius
            far = dx * dx + dy * dy
            if far <= 1:
                light = max(0.0, (lx * dx + ly * dy + lz * math.sqrt(1 - far)))
                light *= 1 - 0.16 * (math.sin(dx * 7 + 1) * math.cos(dy * 6 - 0.5) > 0.45)
                put(col, row, ramp[1 + min(8, int(light * 8.6))], 1 + int(light * 5.6))

    # Four ridges, farthest first; each hides what is behind it.
    for depth, (base, swing, waves, phase) in enumerate(SCENE["ridges"]):
        def crest(col):
            x = col / cols * math.tau
            return rows * (base + swing * (0.6 * math.sin(x * waves + phase) + 0.3 * math.sin(x * waves * 2.3 + phase * 2) + 0.1 * math.sin(x * waves * 6.1)))
        for col in range(cols):
            top = crest(col)
            slope = crest(col + 1) - crest(col - 1)
            for row in range(max(0, math.ceil(top)), rows):
                below = row - top
                if below < 1:
                    put(col, row, "/" if slope < -0.22 else "\\" if slope > 0.22 else "_" if below > 0.5 else "-", depth + 3)
                    continue
                light = max(0.0, 0.72 - below / (rows * 0.13)) + 0.10 * math.sin(col * 0.35 + row * 0.9) - slope * 0.5
                char = ramp[max(0, min(7, int(light * 7 + rand.random() * 1.2)))]
                put(col, row, char, int(depth * 0.8 + light * 2.2))

    def escape(text):
        return text.replace("&", "&amp;").replace("<", "&lt;")

    text = []
    for tone, layer in zip(tones, layers):
        text.append(f'<g fill="{tone}">')
        for row, chars in enumerate(layer):
            line = "".join(chars).rstrip()
            if line:
                text.append(f'<text xml:space="preserve" x="0" y="{(row + 0.8) * cell_h:.1f}">{escape(line)}</text>')
        text.append("</g>")

    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}">
<defs>
<linearGradient id="sky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{PAGE}"/><stop offset="0.6" stop-color="{mix(PAGE, ACCENT, 0.045)}"/><stop offset="1" stop-color="{PAGE}"/></linearGradient>
<radialGradient id="glow" gradientUnits="userSpaceOnUse" cx="{width * x}" cy="{height * y}" r="{height * 0.5}"><stop offset="0" stop-color="{ACCENT}" stop-opacity="0.10"/><stop offset="0.4" stop-color="{ACCENT}" stop-opacity="0.035"/><stop offset="1" stop-color="{ACCENT}" stop-opacity="0"/></radialGradient>
<pattern id="scan" width="16" height="6" patternUnits="userSpaceOnUse"><rect width="16" height="2" y="4" fill="#000" fill-opacity="0.32"/></pattern>
</defs>
<rect width="100%" height="100%" fill="url(#sky)"/><rect width="100%" height="100%" fill="url(#glow)"/>
<g font-family="{MONO}" font-size="{size}">{''.join(text)}</g>
<rect width="100%" height="100%" fill="url(#scan)"/>
</svg>"""


def wallpaper(draw, width=3840, height=2160):
    base = OUT / f"wallpapers/{ID}"
    (base / "contents/images").mkdir(parents=True, exist_ok=True)
    source, picture = HERE / f"{ID}.svg", base / f"contents/images/{width}x{height}.{PICTURE}"
    source.write_text(draw(SimpleNamespace(**globals()), width, height) if draw else hills(width, height))
    if PICTURE == "png":
        subprocess.run(["rsvg-convert", "-o", str(picture), str(source)], check=True)
    else:
        # A little grain, always the same, so that dark gradients don't show steps.
        drawn = subprocess.run(["rsvg-convert", str(source)], check=True, capture_output=True).stdout
        subprocess.run(["magick", "png:-", "-seed", "7", "-attenuate", "0.12", "+noise", "Gaussian", "-strip", "-quality", "92", str(picture)], input=drawn, check=True)
    subprocess.run(["magick", str(picture), "-resize", "500x", "-strip", "-define", "png:exclude-chunks=date,time", str(base / "contents/screenshot.png")], check=True)
    source.unlink()
    write_json(f"wallpapers/{ID}/metadata.json", {"KPlugin": {"Authors": [{"Name": "coluracetam"}], "Id": ID, "License": "MIT", "Name": NAME}})


LAYOUT = """// A top bar and a dock. Plasma uses this only if you ask for the theme's layout as well.
const bar = new Panel;
bar.location = "top";
bar.height = Math.round(gridUnit * 1.6);
bar.floating = false;
for (const name of ["kickoff", "appmenu", "panelspacer", "systemtray"]) {
    bar.addWidget("org.kde.plasma." + name);
}
const clock = bar.addWidget("org.kde.plasma.digitalclock");
clock.currentConfigGroup = ["Appearance"];
clock.writeConfig("dateDisplayFormat", 1);  // The date beside the time, on one line,
clock.writeConfig("autoFontAndSize", false);  // in the size of the menus next to it.
clock.writeConfig("fontSize", 10);
clock.writeConfig("fontWeight", 500);

const dock = new Panel;
dock.location = "bottom";
dock.height = Math.round(gridUnit * 3.4);
dock.lengthMode = "fit";
dock.alignment = "center";
dock.floating = true;
dock.addWidget("org.kde.plasma.icontasks");

for (const desktop of desktopsForActivity(currentActivity())) {
    desktop.wallpaperPlugin = "org.kde.image";
}
"""


# --- Global Theme ------------------------------------------------------------

def global_theme():
    base = f"plasma/look-and-feel/{ID}"
    body, small, fixed, title = font(10, FONT), font(8, FONT), font(10), font(10, TITLE_FONT, TITLE_WEIGHT)
    write_json(f"{base}/metadata.json", plugin("Plasma/LookAndFeel", ABOUT or f"{HUE}, monospaced", "Global Themes"))
    write(f"{base}/contents/defaults", f"""[kdeglobals][KDE]
widgetStyle=Breeze

[kdeglobals][General]
ColorScheme={ID}
font={body}
fixed={fixed}
menuFont={body}
toolBarFont={body}
smallestReadableFont={small}

[kdeglobals][WM]
activeFont={title}

[kdeglobals][Icons]
Theme={ICONS}

[plasmarc][Theme]
name={ID}

[Wallpaper]
Image={ID}

[kcminputrc][Mouse]
cursorTheme=breeze_cursors

[kwinrc][org.kde.kdecoration2]
library=org.kde.kwin.aurorae
theme=__aurorae__svg__{ID}
""")
    if DOCK:
        write(f"{base}/contents/layouts/defaults", f"""[kwinrc][org.kde.kdecoration2]
ButtonsOnLeft={LEFT}
ButtonsOnRight={RIGHT}
""")
        write(f"{base}/contents/layouts/org.kde.plasma.desktop-layout.js", LAYOUT)
    # Plasma keeps a Global Theme's fonts when you switch to one that names none.
    dark = "dark" in ICONS
    script = """#!/bin/sh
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
"""
    if DOCK:
        script = script.replace('[ -z "$1" ]', """# Title bar buttons, if you used the theme's layout. Your panels stay as they are.
for key in ButtonsOnLeft ButtonsOnRight; do
    kwriteconfig6 --file "$config/kdedefaults/kwinrc" --group org.kde.kdecoration2 --key "$key" --delete
done
dbus-send --session --type=method_call --dest=org.kde.KWin /KWin org.kde.KWin.reconfigure
[ -z "$1" ]""")
    write(f"{base}/undo.sh", script if dark else script.replace("Breeze Dark", "Breeze").replace("breezedark", "breeze"))
    previews = HERE / "previews" / ID
    if previews.is_dir():
        shutil.copytree(previews, OUT / base / "contents/previews", dirs_exist_ok=True)


def build(theme):
    use(theme)
    color_scheme()
    plasma_style()
    window_decoration()
    konsole()
    editor()
    wallpaper(theme.get("wallpaper"))
    global_theme()


if __name__ == "__main__":
    shutil.rmtree(OUT, ignore_errors=True)
    # Side by side, because drawing a wallpaper is slow. Forked, so that each has a palette of its own.
    jobs = [multiprocessing.get_context("fork").Process(target=build, args=(one,)) for one in THEMES]
    for job in jobs:
        job.start()
    for job in jobs:
        job.join()
    if any(job.exitcode for job in jobs):
        raise SystemExit("A theme did not build")
    print("Built", sum(1 for p in OUT.rglob("*") if p.is_file()), "files in", OUT.name)
