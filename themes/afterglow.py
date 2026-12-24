"""Afterglow: dark plum glass with a lit rim, over a bloom of the last light of the day."""
import math

CORAL, GOLD, VIOLET = "#ff8a7a", "#ffc46b", "#b78cff"


def buttons(k, kind):
    """Tinted glass beads that fill with color when you point at them."""
    color = {"close": CORAL, "minimize": GOLD, "maximize": VIOLET, "restore": VIOLET}.get(kind)
    quiet = k.mix(k.PANEL, k.TEXT, 0.18)
    if not color:
        return {
            "active": (k.TEXT2, None, None), "inactive": (k.MUTED, None, None), "hover": (k.TEXT, quiet, None),
            "pressed": (k.TEXT, k.mix(k.PANEL, k.TEXT, 0.3), None), "deactivated": (quiet, None, None),
        }
    ink = k.mix(color, "#000000", 0.74)
    return {
        "active": (None, k.mix(k.PANEL, color, 0.34), color), "inactive": (None, k.mix(k.PANEL, k.TEXT, 0.08), k.mix(k.PANEL, k.TEXT, 0.30)),
        "hover": (ink, color, color), "pressed": (ink, k.mix(color, "#000000", 0.2), color), "deactivated": (None, k.mix(k.PANEL, k.TEXT, 0.06), None),
    }


THEME = {
    "ID": "Afterglow", "NAME": "Afterglow", "HUE": "Plum and coral",
    "ABOUT": "Dark plum glass with a lit rim, round buttons on the left and a bloom of evening light",
    "darker": ["#17131f", "#1f1a2a", "#292337", "#3b324c"],
    "TEXT": "#f6f1fb", "TEXT2": "#ddd4e8", "MUTED": "#cbc1d8",
    "ACCENT": "#ffa793", "DANGER": "#ff95a4", "SUCCESS": "#8fe0b0", "WARNING": "#ffce7a", "PRO": "#cfb2ff", "CONFLICT": "#ffb27d",
    "BRIGHT": "#ffffff", "FUNCTION": "#a9c8ff", "TINT": 0.07, "ALT": -0.08,
    "SELECT": "#7a3cc4", "ON": "#ffffff",
    "ON_ACCENT": {"Inactive": "#efe2ff", "Link": "#dfe6ff", "Negative": "#ffe3e6", "Neutral": "#ffedc8", "Positive": "#d6ffe6"},
    "ANSI": ["DANGER", "SUCCESS", "WARNING", "#9dbdff", "PRO", "#86dbe6"],
    "FONT": "Adwaita Sans", "TITLE_FONT": "Adwaita Sans", "TITLE_WEIGHT": 600,
    "PICTURE": "jpg", "DOCK": True, "LEFT": "XIA", "RIGHT": "",
    "PAD": 62, "TITLE": 24, "EDGE_Y": 7, "EDGE_X": 12, "GAP": 8, "BUTTON": 14, "SIDE": 4, "FOOT": 6,
    "SHAPE": {
        "corner": ("round", 18), "panel_corner": ("round", 15), "margin": 3, "panel_margin": 3,
        "opacity": 0.76, "behind": (1.0, 0.65, 1.9),
        "window_corner": {"topleft": ("round", 14), "topright": ("round", 14), "bottomleft": ("round", 6), "bottomright": ("round", 6)},
        "button_corner": ("round", 7), "glyph_size": 0.72, "glyph": 2.1,
        "glyphs": {"close": "M5.5 5.5L12.5 12.5M12.5 5.5L5.5 12.5", "minimize": "M5 9H13", "maximize": "M9 5V13M5 9H13", "restore": "M5.5 9H12.5"},
        # The rim is bright on top, where the light falls, and nearly gone at the bottom.
        "popup": [(0, 1, "#fff2ee", 0.50, 0.12), (1, 2, "#fff2ee", 0.13, 0.02)],
        "popup_shadow": ("soft", 30, 0.46), "panel_shadow": ("soft", 18, 0.28),
        "window": [(0, 1, "#0b0811", 1), (1, 2, "#ffd9cf", 0.24)], "window_dim": [(0, 1, "#0b0811", 1), (1, 2, "#ffffff", 0.09)],
        "body": "CARD", "drop": 14, "shadow": ("soft", 48, 0.6), "buttons": buttons,
    },
}


def wallpaper(k, width, height):
    """Sheets of colored glass, each inside the last, turning around one point like a shell."""
    tones = ("#2a1a4a", "#43226e", "#66297f", "#912f80", "#bf3d73", "#e25a63", "#f5835a", "#ffb163", "#ffdc94")
    px, py = width * 0.735, height * 0.93
    defs, out = [], []
    for at, tone in enumerate(tones):
        shade = k.mix("#0a0514", "#5a0f3c", at / len(tones))
        r = height * 1.22 * 0.80 ** at
        turn = math.radians(212 + at * 9.5)
        cx, cy = px + r * math.cos(turn), py + r * math.sin(turn)
        # Along the line from the shared point to the far rim: the color of the sheet around it, then its own.
        x1, y1, x2, y2 = px, py, px + 2 * r * math.cos(turn), py + 2 * r * math.sin(turn)
        deep, light = k.mix(tones[at - 1], "#3a0f45", 0.35) if at else "#140d22", k.mix(tone, "#ffffff", 0.16)
        defs.append(f'<linearGradient id="g{at}" gradientUnits="userSpaceOnUse" x1="{x1:.0f}" y1="{y1:.0f}" x2="{x2:.0f}" y2="{y2:.0f}">'
                    f'<stop offset="0" stop-color="{deep}"/><stop offset="0.62" stop-color="{tone}"/><stop offset="1" stop-color="{light}"/></linearGradient>')
        defs.append(f'<linearGradient id="r{at}" gradientUnits="userSpaceOnUse" x1="{x1:.0f}" y1="{y1:.0f}" x2="{x2:.0f}" y2="{y2:.0f}">'
                    f'<stop offset="0.25" stop-color="#fff" stop-opacity="0"/><stop offset="1" stop-color="#fff2e6" stop-opacity="0.75"/></linearGradient>')
        defs.append(f'<radialGradient id="s{at}" gradientUnits="userSpaceOnUse" cx="{cx:.0f}" cy="{cy:.0f}" r="{r + 190:.0f}">'
                    f'<stop offset="{r * 0.9 / (r + 190):.4f}" stop-color="{shade}" stop-opacity="0.66"/><stop offset="{(r + 60) / (r + 190):.4f}" stop-color="{shade}" stop-opacity="0.26"/>'
                    f'<stop offset="1" stop-color="{shade}" stop-opacity="0"/></radialGradient>')
        out.append(f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r + 190:.1f}" fill="url(#s{at})"/>'
                   f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r:.1f}" fill="url(#g{at})"/>'
                   f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r - 2:.1f}" fill="none" stroke="url(#r{at})" stroke-width="4"/>')
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}">
<defs>
<linearGradient id="sky" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#0d0918"/><stop offset="0.55" stop-color="#1b1233"/><stop offset="1" stop-color="#37194a"/></linearGradient>
<radialGradient id="warm" gradientUnits="userSpaceOnUse" cx="{px:.0f}" cy="{py:.0f}" r="{width * 0.5:.0f}"><stop offset="0" stop-color="#ff8f6b" stop-opacity="0.42"/><stop offset="1" stop-color="#ff8f6b" stop-opacity="0"/></radialGradient>
{"".join(defs)}
</defs>
<rect width="100%" height="100%" fill="url(#sky)"/><rect width="100%" height="100%" fill="url(#warm)"/>
{"".join(out)}
</svg>"""
