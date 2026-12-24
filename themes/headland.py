"""Headland Light and Headland Dark: quiet surfaces, round colored buttons on the left, and one coast by day and by night."""
import math

CORAL, AMBER, GREEN = "#f0665d", "#f2b740", "#45ba66"

# Glyphs for a 14 pixel disc, on the same 18 pixel grid as the others.
GLYPHS = {
    "close": "M5.5 5.5L12.5 12.5M12.5 5.5L5.5 12.5", "minimize": "M5 9H13",
    "maximize": "M9 5V13M5 9H13", "restore": "M5.5 9H12.5",
}


def buttons(k, kind):
    """Colored discs. What each one does shows when you point at it."""
    color = {"close": CORAL, "minimize": AMBER, "maximize": GREEN, "restore": GREEN}.get(kind)
    quiet = k.mix(k.PANEL, k.TEXT, 0.17)
    if not color:
        return {
            "active": (k.TEXT2, None, None), "inactive": (k.MUTED, None, None), "hover": (k.TEXT, quiet, None),
            "pressed": (k.TEXT, k.mix(k.PANEL, k.TEXT, 0.3), None), "deactivated": (quiet, None, None),
        }
    edge, ink = k.mix(color, "#000000", 0.14), k.mix(color, "#000000", 0.72)
    return {
        "active": (None, color, edge), "inactive": (None, quiet, k.mix(k.PANEL, k.TEXT, 0.24)), "hover": (ink, color, edge),
        "pressed": (ink, k.mix(color, "#000000", 0.2), edge), "deactivated": (None, k.mix(k.PANEL, k.TEXT, 0.08), None),
    }


COMMON = {
    "FONT": "Adwaita Sans", "TITLE_FONT": "Adwaita Sans", "TITLE_WEIGHT": 600,
    "PICTURE": "jpg", "DOCK": True, "LEFT": "XIA", "RIGHT": "",
    "SELECT": "#0b5bd0", "ON": "#ffffff",
    "PAD": 58, "TITLE": 22, "EDGE_Y": 7, "EDGE_X": 11, "GAP": 8, "BUTTON": 14, "SIDE": 4, "FOOT": 6,
}

SHAPE = {
    "corner": ("round", 14), "panel_corner": ("round", 15), "margin": 2, "panel_margin": 3,
    "window_corner": {"topleft": ("round", 12), "topright": ("round", 12), "bottomleft": ("round", 6), "bottomright": ("round", 6)},
    "button_corner": ("round", 7), "glyph_size": 0.72, "glyph": 2.1, "glyphs": GLYPHS,
    "body": "CARD", "drop": 14, "buttons": buttons,
}

THEMES = [
    COMMON | {
        "ID": "HeadlandLight", "NAME": "Headland Light", "HUE": "Soft white and blue",
        "ABOUT": "Soft white surfaces, round buttons on the left and a coast by day",
        "darker": ["#fefeff", "#f6f7f9", "#f0f1f5", "#fdfdfe"],
        "TEXT": "#1d2026", "TEXT2": "#3a3f49", "MUTED": "#575d69",
        "ACCENT": "#0b5fd6", "DANGER": "#bb2230", "SUCCESS": "#17703a", "WARNING": "#875300", "PRO": "#6b3cc2", "CONFLICT": "#a5430c",
        "BRIGHT": "#000000", "FUNCTION": "#0b5c86", "TINT": 0.05, "ALT": -0.08,
        "ON_ACCENT": {"Inactive": "#e3edff", "Link": "#ece2ff", "Negative": "#ffe3e3", "Neutral": "#ffedc8", "Positive": "#d6ffe2"},
        "ANSI": ["DANGER", "SUCCESS", "WARNING", "ACCENT", "PRO", "#0b6b7d"], "BLACK": "#1d2026", "WHITE": "#5f6572",
        "ICONS": "breeze",
        "SHAPE": SHAPE | {
            "opacity": 0.86, "behind": (1.0, 1.15, 1.5),
            "popup": [(0, 1, "#000000", 0.14)], "popup_shadow": ("soft", 26, 0.24), "panel_shadow": ("soft", 16, 0.12),
            "window": [(0, 1, "#000000", 0.20)], "window_dim": [(0, 1, "#000000", 0.15)], "shadow": ("soft", 44, 0.34),
        },
    },
    COMMON | {
        "ID": "HeadlandDark", "NAME": "Headland Dark", "HUE": "Graphite and blue",
        "ABOUT": "Graphite surfaces, round buttons on the left and a coast at dusk",
        "darker": ["#1b1c20", "#222429", "#282a30", "#373a42"],
        "TEXT": "#eceef3", "TEXT2": "#cbcfd8", "MUTED": "#aeb4c0",
        "ACCENT": "#74b4ff", "DANGER": "#ff9b96", "SUCCESS": "#85dc9f", "WARNING": "#f6c766", "PRO": "#c9b0ff", "CONFLICT": "#ffb07a",
        "BRIGHT": "#ffffff", "FUNCTION": "#a9d4ff", "TINT": 0.06, "ALT": -0.08,
        "ON_ACCENT": {"Inactive": "#e3edff", "Link": "#ece2ff", "Negative": "#ffe3e3", "Neutral": "#ffedc8", "Positive": "#d6ffe2"},
        "ANSI": ["DANGER", "SUCCESS", "WARNING", "ACCENT", "PRO", "#7fd6e0"],
        "SHAPE": SHAPE | {
            "opacity": 0.85, "behind": (1.0, 0.6, 1.6),
            "popup": [(0, 1, "#ffffff", 0.26, 0.10)], "popup_shadow": ("soft", 26, 0.45), "panel_shadow": ("soft", 16, 0.26),
            "window": [(0, 1, "#050507", 1), (1, 2, "#ffffff", 0.15)], "window_dim": [(0, 1, "#050507", 1), (1, 2, "#ffffff", 0.08)], "shadow": ("soft", 44, 0.6),
        },
    },
]


def wallpaper(k, width, height):
    """Hills folding down to the sea, each a smooth sheet that shades the one behind it."""
    night = k.ID.endswith("Dark")
    sky = ("#080b1b", "#1b2150", "#6a3d78", "#d9776c") if night else ("#8fbdf3", "#c9def9", "#fbe6d8", "#ffd2b0")
    # Left, middle and right color of each sheet, farthest first.
    sheets = (
        ("#2b3472", "#6b4386", "#c0617a"), ("#222c6b", "#573b86", "#a14d7c"), ("#1b2560", "#43347c", "#80427a"),
        ("#151d50", "#30296a", "#5b356f"), ("#10163f", "#221f55", "#3d2a5e"), ("#0b0f2c", "#171640", "#271d48"),
    ) if night else (
        ("#cfe0fa", "#f3dfe6", "#ffc9ab"), ("#a5c8f7", "#dcc4ea", "#ffa98f"), ("#78abf2", "#b3a2e6", "#fb8a86"),
        ("#4f8bea", "#8a80de", "#ea6c8c"), ("#326cdb", "#6660cf", "#c4549b"), ("#1f50bd", "#4744b4", "#8f42a0"),
    )
    crests = (
        (0.500, 0.060, 0.80, 0.3), (0.570, 0.085, 0.95, 2.4), (0.660, 0.090, 0.85, 4.3),
        (0.750, 0.085, 1.10, 0.9), (0.850, 0.080, 0.90, 3.4), (0.955, 0.075, 1.20, 5.4),
    )
    out, defs = [], []
    sx, sy, r = (2850, 720, 150) if night else (2720, 640, 190)
    disc = "#ffd9b8" if night else "#fffaf0"
    deep = "#04061a" if night else "#1f3fae"
    out.append(f'<circle cx="{sx}" cy="{sy}" r="{r * 6}" fill="url(#glow)"/><circle cx="{sx}" cy="{sy}" r="{r}" fill="{disc}"/>')

    for at, ((base, swing, waves, phase), colors) in enumerate(zip(crests, sheets)):
        def edge(x):
            t = x / width * math.tau * waves
            return height * (base + swing * (0.72 * math.sin(t + phase) + 0.28 * math.sin(t * 1.9 + phase * 1.6)))
        line = [(x, edge(x)) for x in range(-160, width + 161, 16)]
        top = "M" + "L".join(f"{x},{y:.1f}" for x, y in line)
        sheet = f"{top}V{height + 200}H-160Z"
        low, high = min(y for _, y in line), max(y for _, y in line)
        defs.append(f'<linearGradient id="side{at}" x1="0" x2="1" y1="0" y2="0.12">{"".join(f"""<stop offset="{o}" stop-color="{c}"/>""" for o, c in zip((0, 0.5, 1), colors))}</linearGradient>')
        defs.append(f'<linearGradient id="fall{at}" gradientUnits="userSpaceOnUse" x1="0" y1="{low:.0f}" x2="0" y2="{high + height * 0.24:.0f}">'
                    f'<stop offset="0.25" stop-color="{deep}" stop-opacity="0"/><stop offset="1" stop-color="{deep}" stop-opacity="{0.6 if night else 0.30}"/></linearGradient>')
        defs.append(f'<clipPath id="in{at}"><path d="{sheet}"/></clipPath>')
        # Stacked strokes instead of a blur, which would fade at the edges of the picture.
        def halo(color, strength, reach, rise):
            return "".join(f'<path d="{top}" transform="translate(0,{rise})" fill="none" stroke="{color}" stroke-opacity="{strength * (1 - step / 24):.4f}" stroke-width="{reach * (step + 1) / 24:.1f}"/>' for step in range(24))
        out.append(halo("#02030c" if night else "#2a3a80", 0.050 if night else 0.020, 250, -8))
        out.append(f'<path d="{sheet}" fill="url(#side{at})"/><path d="{sheet}" fill="url(#fall{at})"/>')
        out.append(f'<g clip-path="url(#in{at})">{halo("#ffffff", 0.011 if night else 0.034, 460, 0)}</g>')
        out.append(f'<path d="{top}" fill="none" stroke="url(#shine)" stroke-width="3"/>')

    stops = "".join(f'<stop offset="{at}" stop-color="{color}"/>' for at, color in zip((0, 0.26, 0.48, 0.66), sky))
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}">
<defs>
<linearGradient id="sky" x1="0.35" y1="0" x2="0.5" y2="1">{stops}</linearGradient>
<radialGradient id="glow"><stop offset="0" stop-color="{disc}" stop-opacity="{0.55 if night else 0.9}"/><stop offset="0.25" stop-color="{disc}" stop-opacity="{0.2 if night else 0.42}"/><stop offset="1" stop-color="{disc}" stop-opacity="0"/></radialGradient>
<linearGradient id="shine" x1="0" x2="1" y1="0" y2="0"><stop offset="0" stop-color="#fff" stop-opacity="{0.10 if night else 0.35}"/><stop offset="0.7" stop-color="#fff" stop-opacity="{0.38 if night else 0.8}"/><stop offset="1" stop-color="#fff" stop-opacity="{0.12 if night else 0.35}"/></linearGradient>
{"".join(defs)}
</defs>
<rect width="100%" height="100%" fill="url(#sky)"/>
{"".join(out)}
</svg>"""
