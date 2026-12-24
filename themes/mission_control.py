"""Mission Control: charcoal consoles with cut corners, amber lamps and cyan readouts."""
import math
import random


def buttons(k, kind):
    """Keys on a console: outlined, and lit when pressed."""
    hot = k.DANGER if kind == "close" else k.ACCENT
    steel = k.mix(k.PANEL, k.TEXT, 0.35)
    return {
        "active": (k.ACCENT, k.PAGE, steel),
        "inactive": (k.MUTED, None, k.mix(k.CARD, k.MUTED, 0.4)),
        "hover": (k.PAGE, hot, hot),
        "pressed": (k.PAGE, k.mix(hot, k.PAGE, 0.3), k.mix(hot, k.PAGE, 0.3)),
        "deactivated": (k.mix(k.PANEL, k.MUTED, 0.45), None, k.mix(k.PANEL, k.MUTED, 0.25)),
    }


CUT = {"topleft": ("cut", 10), "topright": ("square", 0), "bottomleft": ("square", 0), "bottomright": ("cut", 10)}

THEME = {
    "ID": "MissionControl", "NAME": "Mission Control", "HUE": "Charcoal and amber",
    "ABOUT": "Charcoal consoles with cut corners, amber lamps and cyan readouts",
    "darker": ["#111315", "#17191c", "#1f2225", "#292d31"],
    "TEXT": "#dfe3e4", "TEXT2": "#b9c0c4", "MUTED": "#a0a8ad",
    "ACCENT": "#ffb547", "DANGER": "#ff8f7d", "SUCCESS": "#93d889", "WARNING": "#eadb5c", "PRO": "#67d3e6", "CONFLICT": "#ff9f5c",
    "BRIGHT": "#ffffff", "FUNCTION": "#a8e6f1", "TINT": 0.08,
    "ON_ACCENT": {"Inactive": "#3f2a05", "Link": "#063a55", "Negative": "#66140a", "Neutral": "#453300", "Positive": "#0c4216"},
    # Terminal colors 1 to 6: lamps, then readouts.
    "ANSI": ["DANGER", "SUCCESS", "ACCENT", "#7fb2f0", "#d6a5e0", "PRO"],
    "FONT": "Noto Sans", "TITLE_FONT": "Hack", "ALIGN": "Left",
    "PICTURE": "jpg",
    "PAD": 24, "TITLE": 20, "EDGE_Y": 5, "EDGE_X": 14, "GAP": 5, "SIDE": 4, "FOOT": 6,
    "SHAPE": {
        "corner": CUT, "margin": 2, "window_corner": CUT | {"bottomright": ("cut", 6)},
        "button_corner": {"topleft": ("cut", 4), "topright": ("square", 0), "bottomleft": ("square", 0), "bottomright": ("cut", 4)},
        "popup": [(0, 1, "TEXT", 0.35)],
        "window": [(0, 1, "#5f676d", 1)], "window_dim": [(0, 1, "#3b4146", 1)],
        "bracket": (24, [(0, 2, "ACCENT", 1)]),
        "rule": (1, "ACCENT", 0.45),
        "popup_shadow": ("soft", 14, 0.6), "shadow": ("soft", 24, 0.65),
        "buttons": buttons,
    },
}


def wallpaper(k, width, height):
    """A planet drawn in dots, with its orbits, a transfer path and the scales to read them by."""
    rand = random.Random(1969)
    cx, cy, r = 2640, 1010, 560
    tilt, turn = math.radians(-20), math.radians(35)
    amber, cyan, ink = k.ACCENT, k.PRO, k.TEXT
    out = []

    # Chart paper, fading out behind the planet.
    grid = []
    for x in range(0, width + 1, 120):
        grid.append(f'<rect x="{x}" y="0" width="1.5" height="{height}" fill-opacity="{0.075 if x % 480 == 0 else 0.03}"/>')
    for y in range(0, height + 1, 120):
        grid.append(f'<rect x="0" y="{y}" width="{width}" height="1.5" fill-opacity="{0.075 if y % 480 == 0 else 0.03}"/>')
    for x in range(480, width, 480):
        for y in range(480, height, 480):
            grid.append(f'<path d="M{x - 11},{y}H{x + 12}M{x + 0.75},{y - 11}V{y + 12}" stroke="{ink}" stroke-opacity="0.32" stroke-width="2"/>')
    out.append(f'<g fill="{ink}">{"".join(grid)}</g>')
    for _ in range(230):
        x, y = rand.random() * width, rand.random() * height
        out.append(f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{rand.choice((1.2, 1.6, 2.2)):g}" fill="{ink}" fill-opacity="{rand.uniform(0.15, 0.6):.2f}"/>')

    def spin(x, y, z):
        """Turns the globe on its axis, then leans it toward us."""
        x, z = x * math.cos(turn) + z * math.sin(turn), -x * math.sin(turn) + z * math.cos(turn)
        y, z = y * math.cos(tilt) - z * math.sin(tilt), y * math.sin(tilt) + z * math.cos(tilt)
        return x, y, z

    def globe(lat, lon):
        return spin(math.cos(lat) * math.sin(lon), math.sin(lat), math.cos(lat) * math.cos(lon))

    def orbit(size, lean, node, ahead):
        """The points of a round orbit, seen at an angle; `ahead` picks the half in front of the planet or the one behind."""
        runs, run = [], []
        for at in range(361):
            a = math.radians(at)
            x, y, z = math.cos(a), math.sin(a) * math.sin(lean), math.sin(a) * math.cos(lean)
            x, y = x * math.cos(node) - y * math.sin(node), x * math.sin(node) + y * math.cos(node)
            hidden = z < 0 and math.hypot(x, y) * size < r
            if (z >= 0) == ahead and not hidden:
                run.append((cx + x * size, cy - y * size))
            elif run:
                runs.append(run)
                run = []
        return runs + ([run] if run else [])

    def line(points, color, opacity, thick, more=""):
        return f'<polyline points="{" ".join(f"{x:.1f},{y:.1f}" for x, y in points)}" fill="none" stroke="{color}" stroke-opacity="{opacity}" stroke-width="{thick}" {more}/>'

    orbits = ((735, math.radians(24), math.radians(-18), amber, 0.95), (960, math.radians(13), math.radians(11), cyan, 0.75), (1240, math.radians(9), math.radians(-7), ink, 0.42))
    for size, lean, node, color, strength in orbits:
        for run in orbit(size, lean, node, False):
            out.append(line(run, color, strength * 0.42, 2, 'stroke-dasharray="4 11"'))

    # The dial: a tick for each two degrees, and a number for each thirty.
    dial = r + 88
    for at in range(0, 360, 2):
        a, long = math.radians(at), 30 if at % 30 == 0 else 17 if at % 10 == 0 else 8
        out.append(f'<path d="M{cx + dial * math.sin(a):.1f},{cy - dial * math.cos(a):.1f}L{cx + (dial + long) * math.sin(a):.1f},{cy - (dial + long) * math.cos(a):.1f}" stroke="{ink}" stroke-opacity="{0.55 if at % 10 == 0 else 0.26}" stroke-width="2"/>')
        if at % 30 == 0:
            out.append(f'<text x="{cx + (dial + 62) * math.sin(a):.1f}" y="{cy - (dial + 62) * math.cos(a) + 8:.1f}" text-anchor="middle" font-family="{k.MONO}" font-size="23" fill="{ink}" fill-opacity="0.55">{at:03d}</text>')

    out.append(f'<circle cx="{cx}" cy="{cy}" r="{r * 1.32:.0f}" fill="url(#air)"/><circle cx="{cx}" cy="{cy}" r="{r}" fill="url(#ball)"/>')

    # Meridians and parallels on the near side.
    for lon in range(0, 360, 15):
        run = [globe(math.radians(lat), math.radians(lon)) for lat in range(-90, 91, 3)]
        out.append(line([(cx + x * r, cy - y * r) for x, y, z in run if z > 0], ink, 0.10, 1.5) if sum(z > 0 for *_, z in run) > 1 else "")
    for lat in range(-75, 90, 15):
        run, part = [], []
        for lon in range(0, 364, 3):
            x, y, z = globe(math.radians(lat), math.radians(lon))
            if z > 0:
                part.append((cx + x * r, cy - y * r))
            elif part:
                run.append(part)
                part = []
        for part in run + [part]:
            out.append(line(part, amber if lat == 0 else ink, 0.35 if lat == 0 else 0.10, 1.5) if len(part) > 1 else "")

    def land(x, y, z):
        """Made-up continents, from a few waves laid across each other."""
        return (math.sin(2.1 * x + 1.3) * math.cos(1.7 * y - 0.4) + math.sin(3.3 * z + 2.2 * y + 0.5) * 0.7
                + math.sin(5.1 * x - 3.7 * z + 1.9 + 1.4 * math.sin(4 * y)) * 0.55 + math.sin(8.3 * y + 6.1 * x + 2 * math.sin(5 * z)) * 0.42
                + math.sin(14.7 * z - 11.4 * x + 7 * y) * 0.26 + math.sin(23 * x + 19 * y) * 0.13)

    dots, sun = [], (-0.66, 0.50, 0.56)
    for row in range(1, 112):
        lat = math.pi * (row / 112 - 0.5)
        count = max(1, round(224 * math.cos(lat)))
        for at in range(count):
            lon = (at + 0.5 * (row % 2)) / count * math.tau
            raw = (math.cos(lat) * math.sin(lon), math.sin(lat), math.cos(lat) * math.cos(lon))
            x, y, z = globe(lat, lon)
            if z < 0.03:
                continue
            light = max(0, x * sun[0] + y * sun[1] + z * sun[2])
            ground = land(*raw) > 0.22 or abs(lat) > 1.32
            strength = (0.14 + 0.86 * light ** 0.8) if ground else 0.05 + 0.16 * light
            color = k.mix(amber, "#fff3da", light * 0.45) if ground else cyan
            dots.append(f'<circle cx="{cx + x * r:.1f}" cy="{cy - y * r:.1f}" r="{(3.5 if ground else 1.9) * (0.45 + 0.55 * z):.1f}" fill="{color}" fill-opacity="{strength:.2f}"/>')
    out.append("".join(dots))
    out.append(f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="url(#rim)" stroke-width="4"/>')

    # Orbits in front, with a craft and the stretch it has just flown.
    for (size, lean, node, color, strength), where in zip(orbits, (0.30, 0.17, 0.80)):
        for run in orbit(size, lean, node, True):
            out.append(line(run, color, strength * 0.7, 2.5))
            if len(run) < 60:
                continue
            at = int(len(run) * where)
            for step in range(26):
                a, b = run[min(len(run) - 1, at + step)], run[min(len(run) - 1, at + step + 1)]
                out.append(line([a, b], color, round((1 - step / 26) * strength, 3), 7, 'stroke-linecap="round"'))
            x, y = run[at]
            out.append(f'<circle cx="{x:.0f}" cy="{y:.0f}" r="42" fill="{color}" fill-opacity="0.13"/><rect x="{x - 9:.0f}" y="{y - 9:.0f}" width="18" height="18" transform="rotate(45 {x:.0f} {y:.0f})" fill="{k.PAGE}" stroke="{color}" stroke-width="4"/>')
            out.append(f'<path d="M{x - 38:.0f},{y - 24:.0f}v-14h14M{x + 38:.0f},{y - 24:.0f}v-14h-14M{x - 38:.0f},{y + 24:.0f}v14h14M{x + 38:.0f},{y + 24:.0f}v14h-14" fill="none" stroke="{color}" stroke-opacity="0.85" stroke-width="2.5"/>')

    # The way there: a long arc from the lower left, marked at even times.
    start, pull1, pull2, end = (-60, 1830), (900, 1980), (1560, 1660), (1968, 1236)

    def path(t):
        return tuple((1 - t) ** 3 * a + 3 * (1 - t) ** 2 * t * b + 3 * (1 - t) * t * t * c + t ** 3 * d for a, b, c, d in zip(start, pull1, pull2, end))

    out.append(line([path(t / 80) for t in range(81)], amber, 0.75, 3, 'stroke-dasharray="22 13"'))
    for at in range(1, 10):
        x, y = path(at / 10)
        ax, ay = path(at / 10 + 0.01)
        size = math.hypot(ax - x, ay - y)
        nx, ny = -(ay - y) / size, (ax - x) / size
        out.append(f'<path d="M{x - nx * 16:.0f},{y - ny * 16:.0f}L{x + nx * 16:.0f},{y + ny * 16:.0f}" stroke="{amber}" stroke-width="3"/>')
        out.append(f'<text x="{x + nx * 48:.0f}" y="{y + ny * 48 + 7:.0f}" text-anchor="middle" font-family="{k.MONO}" font-size="21" fill="{amber}" fill-opacity="0.7">{at * 8:02d}</text>')
    x, y = path(0.62)
    out.append(f'<circle cx="{x:.0f}" cy="{y:.0f}" r="30" fill="{amber}" fill-opacity="0.16"/><circle cx="{x:.0f}" cy="{y:.0f}" r="9" fill="{amber}"/>')

    # Marks along the edge of the chart.
    edge = [f'<path d="M{at},0v{26 if at % 480 == 0 else 13}M{at},{height}v{-26 if at % 480 == 0 else -13}"/>' for at in range(60, width, 60)]
    edge += [f'<path d="M0,{at}h{26 if at % 480 == 0 else 13}M{width},{at}h{-26 if at % 480 == 0 else -13}"/>' for at in range(60, height, 60)]
    out.append(f'<g stroke="{ink}" stroke-opacity="0.3" stroke-width="2">{"".join(edge)}</g>')

    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}">
<defs>
<radialGradient id="sky" gradientUnits="userSpaceOnUse" cx="{cx}" cy="{cy}" r="{width * 0.72:.0f}"><stop offset="0" stop-color="#24292d"/><stop offset="0.5" stop-color="#15181a"/><stop offset="1" stop-color="#0c0d0f"/></radialGradient>
<radialGradient id="ball" cx="0.27" cy="0.24" r="0.95"><stop offset="0" stop-color="#2c3338"/><stop offset="0.5" stop-color="#14181b"/><stop offset="1" stop-color="#090a0b"/></radialGradient>
<radialGradient id="air"><stop offset="0.72" stop-color="{amber}" stop-opacity="0.16"/><stop offset="0.84" stop-color="{amber}" stop-opacity="0.045"/><stop offset="1" stop-color="{amber}" stop-opacity="0"/></radialGradient>
<linearGradient id="rim" x1="0" y1="0.1" x2="1" y2="0.8"><stop offset="0" stop-color="#ffe3b0"/><stop offset="0.45" stop-color="{amber}" stop-opacity="0.45"/><stop offset="1" stop-color="{amber}" stop-opacity="0.08"/></linearGradient>
</defs>
<rect width="100%" height="100%" fill="url(#sky)"/>
{"".join(out)}
</svg>"""
