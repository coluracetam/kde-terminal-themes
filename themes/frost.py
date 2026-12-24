"""Frost: see-through panes with round corners, over ice and northern lights."""
import math
import random


def buttons(k, kind):
    """Small discs of ice."""
    hot = k.DANGER if kind == "close" else k.ACCENT
    return {
        "active": (k.TEXT, k.mix(k.PANEL, k.TEXT, 0.14), None),
        "inactive": (k.MUTED, k.mix(k.CARD, k.TEXT, 0.06), None),
        "hover": (k.PAGE, hot, None),
        "pressed": (k.PAGE, k.mix(hot, k.PAGE, 0.3), None),
        "deactivated": (k.mix(k.PANEL, k.MUTED, 0.45), None, None),
    }


THEME = {
    "ID": "Frost", "NAME": "Frost", "HUE": "Cool gray-blue",
    "ABOUT": "Frosted panes with round corners, in cool gray-blue",
    "darker": ["#161d28", "#1b2431", "#232e3e", "#2b384a"],
    "TEXT": "#e6eef7", "TEXT2": "#c2d0e0", "MUTED": "#a9b9cb",
    "ACCENT": "#93d5ef", "DANGER": "#f6a3ab", "SUCCESS": "#96dcb8", "WARNING": "#efd08f", "PRO": "#bdbcf8", "CONFLICT": "#efb496",
    "BRIGHT": "#ffffff", "FUNCTION": "#c3e7f6", "TINT": 0.08,
    "ON_ACCENT": {"Inactive": "#1b3a4a", "Link": "#2a1f78", "Negative": "#6b0f1e", "Neutral": "#4a3000", "Positive": "#0b4026"},
    # Terminal colors 1 to 6. Blue is a deeper ice than the cyan, which is the accent.
    "ANSI": ["DANGER", "SUCCESS", "WARNING", "#8fb8f2", "PRO", "ACCENT"],
    "FONT": "Noto Sans", "TITLE_FONT": "Noto Sans", "TITLE_WEIGHT": 500,
    "PICTURE": "jpg",
    "PAD": 40, "TITLE": 22, "EDGE_Y": 7, "EDGE_X": 12, "GAP": 8, "SIDE": 4, "FOOT": 5,
    "SHAPE": {
        "corner": ("round", 14), "opacity": 0.84, "margin": 2,
        "window_corner": {"topleft": ("round", 12), "topright": ("round", 12), "bottomleft": ("round", 5), "bottomright": ("round", 5)},
        "button_corner": ("round", 9),
        "popup": [(0, 1, "TEXT", 0.22)],
        "window": [(0, 1, "#5d6f86", 1)], "window_dim": [(0, 1, "#38465a", 1)],
        "popup_shadow": ("soft", 24, 0.42), "shadow": ("soft", 40, 0.5),
        "buttons": buttons,
    },
}


def wallpaper(k, width, height):
    """Broken ice on a still lake, with mountains and northern lights behind it."""
    rand = random.Random(66)
    shore = 1330
    out = []

    for _ in range(520):
        x, y = rand.random() * width, rand.random() ** 1.2 * 1050
        out.append(f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{rand.choice((1, 1.3, 1.7, 2.3)):g}" fill="#fff" fill-opacity="{rand.uniform(0.15, 0.8) * (1 - y / 1300):.2f}"/>')

    # Each curtain is a row of thin rays that stand on a folded line.
    curtains = []
    for base, swing, tall, tint, power, waves, phase in (
        (560, 120, 520, "violet", 0.30, 1.5, 0.6), (760, 150, 640, "teal", 0.44, 1.2, 2.5), (905, 95, 430, "green", 0.40, 1.8, 4.4),
    ):
        rays, x = [], -120.0
        while x < width + 120:
            t = x / width * math.tau
            foot = base + swing * (0.65 * math.sin(t * waves + phase) + 0.35 * math.sin(t * waves * 2.7 + phase * 1.7))
            folds = 0.5 + 0.5 * math.sin(t * waves * 5.1 + 2.2 * math.sin(t * 1.9 + phase))
            strength = power * (0.25 + 0.75 * folds) * (0.75 + 0.25 * rand.random()) * (0.45 + 0.55 * math.sin(math.pi * min(1, max(0, x / width))) ** 0.7)
            reach = tall * (0.55 + 0.45 * folds) * rand.uniform(0.88, 1.08)
            rays.append(f'<rect x="{x:.0f}" y="{foot - reach:.0f}" width="15" height="{reach:.0f}" fill="url(#{tint})" fill-opacity="{strength:.3f}"/>')
            x += 9
        curtains.append(f'<g filter="url(#ray)">{"".join(rays)}</g>')
    lights = "".join(curtains)
    out.append(f'<g id="lights">{lights}</g>')

    def jagged(points, rough):
        """Breaks a line again and again, as a mountain's edge is broken."""
        while len(points) < 90:
            more = [points[0]]
            for (ax, ay), (bx, by) in zip(points, points[1:]):
                more += [((ax + bx) / 2 + rand.uniform(-0.12, 0.12) * (bx - ax), (ay + by) / 2 + rand.uniform(-1, 1) * rough), (bx, by)]
            points, rough = more, rough * 0.52
        return points

    def mountains(peaks, rough, lit, shade, haze, foot):
        """Facets: the side toward the light is snow, the other is shadow, and both fade into mist."""
        crest = jagged(peaks, rough)
        rows = 7
        grid = [crest]
        for row in range(1, rows + 1):
            t = (row / rows) ** 1.15
            grid.append([(x + rand.uniform(-16, 16) * (row < rows), y + (foot - y) * t + rand.uniform(-20, 20) * (row < rows)) for x, y in crest])
        slope = [0.0] * len(crest)
        for at in range(len(crest)):
            a, b = crest[max(0, at - 3)], crest[min(len(crest) - 1, at + 3)]
            slope[at] = (b[1] - a[1]) / max(1, b[0] - a[0])
        faces = []
        for row in range(rows):
            fade = min(1, (row / rows) ** 1.4 * 0.95)
            for at in range(len(crest) - 1):
                a, b, c, d = grid[row][at], grid[row][at + 1], grid[row + 1][at], grid[row + 1][at + 1]
                for tri, lean in (((a, b, c), 0.05), ((b, d, c), -0.05)):
                    light = max(0, min(1, 0.45 - slope[at] * 0.75 + lean + rand.uniform(-0.13, 0.13)))
                    color = k.mix(k.mix(shade, lit, light), haze, fade)
                    faces.append(f'<polygon points="{" ".join(f"{x:.0f},{y:.0f}" for x, y in tri)}" fill="{color}" stroke="{color}" stroke-width="1.5"/>')
        return "".join(faces)

    far = mountains([(-60, 1130), (260, 960), (560, 1090), (930, 880), (1300, 1080), (1720, 930), (2120, 1100), (2520, 850), (2900, 1040), (3300, 900), (3640, 1070), (3900, 960)],
                    60, "#6d86a6", "#2c3f5a", "#40597a", shore)
    near = mountains([(-60, 980), (190, 860), (520, 1120), (820, 1230), (1180, 1290), (1560, 1300), (2000, 1306), (2440, 1290), (2820, 1180), (3180, 940), (3420, 800), (3680, 990), (3900, 900)],
                     56, "#9db6d0", "#1f2d43", "#35506e", shore)
    land = f'<g id="land">{far}<rect y="1010" width="{width}" height="{shore - 1010}" fill="url(#mist)"/>{near}</g>'
    out.append(land)

    # The lake holds the sky and the mountains upside down.
    out.append(f'<rect y="{shore}" width="{width}" height="{height - shore}" fill="url(#lake)"/>')
    out.append(f'<g clip-path="url(#below)"><g transform="translate(0,{shore * 1.72:.0f}) scale(1,-0.72)" opacity="0.62" filter="url(#still)"><use href="#lights"/><use href="#land"/></g></g>')

    # Plates of ice, larger and further apart toward the front.
    plates, y, step = [], shore + 34.0, 15.0
    while y < height + 200:
        depth = min(1, (y - shore) / (height - shore))
        wide = step * 5.2
        x = -wide * rand.random()
        while x < width + wide:
            span = wide * rand.uniform(0.6, 1.4)
            cx, cy = x + span / 2, y + rand.uniform(-0.2, 0.2) * step
            # Open water winds through the middle.
            lane = abs(cx - width * (0.5 + 0.13 * math.sin(depth * 4.2 + 0.4))) / (width * (0.055 + 0.13 * depth))
            if lane > rand.uniform(0.75, 1.25) and rand.random() > 0.05:
                count = rand.randint(7, 11)
                turn = rand.random()
                ring = []
                for at in range(count):
                    angle = (at + turn + rand.uniform(-0.24, 0.24)) / count * math.tau
                    r = rand.uniform(0.84, 1.0)
                    # Blunter than an ellipse, so that no plate ends in a point.
                    across, along = (math.copysign(abs(v) ** 0.62, v) for v in (math.cos(angle), math.sin(angle)))
                    ring.append((cx + across * span * 0.48 * r, cy + along * step * 0.45 * r))
                shape = " ".join(f"{a:.0f},{b:.1f}" for a, b in ring)
                thick = 2 + 13 * depth
                under = " ".join(f"{a:.0f},{b + thick:.1f}" for a, b in ring)
                tone = k.mix(k.mix("#7f9ab8", "#3a5070", min(1, depth * 1.15)), "#a9c3da", rand.uniform(0, 0.22) * (1 - depth * 0.6))
                plates.append(f'<polygon points="{under}" fill="#16243a" fill-opacity="0.9"/><polygon points="{shape}" fill="{tone}"/>')
                plates.append(f'<polygon points="{shape}" fill="url(#sheen)" stroke="#cfe6f5" stroke-opacity="{0.20 + 0.18 * (1 - depth):.2f}" stroke-width="{1 + depth:.1f}"/>')
                if depth > 0.25 and rand.random() < 0.6:      # a crack
                    (ax, ay), (bx, by) = ring[0], ring[count // 2]
                    mx, my = (ax + bx) / 2 + rand.uniform(-0.1, 0.1) * span, (ay + by) / 2 + rand.uniform(-0.12, 0.12) * step
                    plates.append(f'<path d="M{ax:.0f},{ay:.0f}L{mx:.0f},{my:.0f}L{bx:.0f},{by:.0f}" fill="none" stroke="#dff0fa" stroke-opacity="0.22" stroke-width="{1 + depth:.1f}"/>')
            x += span
        y += step
        step *= 1.19
    out.append("".join(plates))

    def fade(name, stops):
        return f'<linearGradient id="{name}" x1="0" y1="0" x2="0" y2="1">{"".join(f"""<stop offset="{at}" stop-color="{color}" stop-opacity="{a}"/>""" for at, color, a in stops)}</linearGradient>'

    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}">
<defs>
{fade("sky", [(0, "#0b111c", 1), (0.35, "#152236", 1), (0.62, "#2f4a68", 1)])}
{fade("violet", [(0, "#8f7df0", 0), (0.45, "#8f7df0", 0.5), (0.85, "#7fb4f0", 1), (1, "#7fb4f0", 0)])}
{fade("teal", [(0, "#7a86f0", 0), (0.35, "#5cb7e0", 0.45), (0.88, "#74ecd2", 1), (1, "#74ecd2", 0)])}
{fade("green", [(0, "#62c8dd", 0), (0.4, "#62d8c8", 0.45), (0.88, "#a6f5cb", 1), (1, "#a6f5cb", 0)])}
{fade("mist", [(0, "#5d7b9b", 0), (0.8, "#6f8fae", 0.45), (1, "#6f8fae", 0.25)])}
<linearGradient id="lake" gradientUnits="userSpaceOnUse" x1="0" y1="{shore}" x2="0" y2="{height}"><stop offset="0" stop-color="#33506f"/><stop offset="0.35" stop-color="#1a2b43"/><stop offset="1" stop-color="#0d1624"/></linearGradient>
<linearGradient id="sheen" x1="0" y1="0" x2="0.4" y2="1"><stop offset="0" stop-color="#d8f3f4" stop-opacity="0.26"/><stop offset="0.6" stop-color="#d8f3f4" stop-opacity="0.02"/><stop offset="1" stop-color="#0d1624" stop-opacity="0.22"/></linearGradient>
<filter id="ray" x="-3%" y="-5%" width="106%" height="110%"><feGaussianBlur stdDeviation="7 11"/></filter>
<filter id="still" x="-3%" y="0" width="106%" height="100%"><feGaussianBlur stdDeviation="10 3"/></filter>
<clipPath id="below"><rect y="{shore}" width="{width}" height="{height - shore}"/></clipPath>
</defs>
<rect width="100%" height="100%" fill="url(#sky)"/>
{"".join(out)}
</svg>"""
