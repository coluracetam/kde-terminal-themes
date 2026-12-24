"""Block Party: loud flat colors, thick outlines and hard shadows, after dark."""
import math
import random

PLUM, PINK, AQUA, LIME, CREAM = "#1d1528", "#ff6b9d", "#45d6cb", "#9be15d", "#fff1d0"


def buttons(k, kind):
    """A colored block for each, outlined like everything else."""
    color = {"close": PINK, "maximize": LIME, "restore": LIME, "minimize": AQUA}.get(kind, CREAM)
    return {
        "active": (PLUM, color, PLUM),
        "inactive": (k.TEXT2, None, k.mix(k.MENU, k.TEXT2, 0.6)),
        "hover": (CREAM, PLUM, PLUM), "hover-inactive": (PLUM, color, k.TEXT2),
        "pressed": (color, PLUM, PLUM),
        "deactivated": (k.mix(PLUM, k.ACCENT, 0.5), None, None), "deactivated-inactive": (k.mix(k.MENU, k.TEXT2, 0.35), None, None),
    }


THEME = {
    "ID": "BlockParty", "NAME": "Block Party", "HUE": "Plum with loud blocks of color",
    "ABOUT": "Loud flat colors on plum, with thick outlines and hard shadows",
    "darker": ["#1d1528", "#251b33", "#2f2340", "#3a2c4e"],
    "TEXT": CREAM, "TEXT2": "#d9c8bd", "MUTED": "#c0afc4",
    "ACCENT": "#ffd23f", "DANGER": "#ff93ad", "SUCCESS": LIME, "WARNING": "#ffb35c", "PRO": "#5fdcd2", "CONFLICT": "#ffa07a",
    "BRIGHT": "#ffffff", "FUNCTION": "#ffb3cd", "TINT": 0.06,
    "ON_ACCENT": {"Inactive": "#4a3a1c", "Link": "#0b3f5c", "Negative": "#7a0f33", "Neutral": "#5a3200", "Positive": "#134a12"},
    # Terminal colors 1 to 6. No blue here, so blue is a lilac.
    "ANSI": ["DANGER", "SUCCESS", "ACCENT", "#a9a4ff", "#ff8fd0", "PRO"],
    "FONT": "Noto Sans", "TITLE_FONT": "Noto Sans", "TITLE_WEIGHT": 800, "ALIGN": "Left",
    "BAR_FILL": "ACCENT", "BAR_INK": PLUM, "BAR_FILL_DIM": "MENU", "BAR_INK_DIM": "TEXT2",
    "PAD": 10, "TITLE": 22, "EDGE_Y": 7, "EDGE_X": 10, "GAP": 6, "BUTTON": 20, "SIDE": 4, "FOOT": 4,
    "SHAPE": {
        "corner": ("square", 0), "margin": 3,
        "button_corner": ("square", 0), "button_line": 2, "glyph": 2,
        "popup": [(0, 3, "TEXT", 1)],
        "window": [(0, 3, "TEXT", 1)], "window_dim": [(0, 3, "#75657f", 1)],
        "rule": (3, "TEXT", 1), "body": "PANEL",
        "popup_shadow": ("hard", 6, AQUA), "shadow": ("hard", 10, PINK, "#120c1a"),
        "buttons": buttons,
    },
}


def wallpaper(k, width, height):
    """A street party after dark, built from flat blocks with thick outlines and hard shadows."""
    rand = random.Random(1984)
    yellow, lilac, shade = k.ACCENT, "#a9a4ff", "#120c1a"
    street, line = 1740, 8
    paints = [PINK, AQUA, yellow, lilac, LIME, "#ff9a5c"]
    out = []

    def dusk(color, much=0.3):
        """The same paint at night."""
        return k.mix(color, PLUM, much)

    def slab(x, y, w, h, color, cast=16, thick=line, edge=CREAM):
        dark = f'<rect x="{x + cast:.0f}" y="{y + cast:.0f}" width="{w:.0f}" height="{h:.0f}" fill="{shade}"/>' if cast else ""
        return dark + f'<rect x="{x:.0f}" y="{y:.0f}" width="{w:.0f}" height="{h:.0f}" fill="{color}" stroke="{edge}" stroke-width="{thick}"/>'

    def shape(points, color, cast=16, thick=line):
        text = " ".join(f"{x:.0f},{y:.0f}" for x, y in points)
        dark = f'<polygon points="{text}" transform="translate({cast},{cast})" fill="{shade}"/>' if cast else ""
        return dark + f'<polygon points="{text}" fill="{color}" stroke="{CREAM}" stroke-width="{thick}" stroke-linejoin="miter"/>'

    # Confetti, on a loose grid so that no two pieces touch.
    for gy in range(6):
        for gx in range(17):
            if rand.random() < 0.42:
                continue
            x, y, size = 110 + gx * 226 + rand.uniform(-70, 70), 70 + gy * 178 + rand.uniform(-52, 52), rand.uniform(15, 27)
            if math.hypot(x - 2960, y - 450) < 360:
                continue
            color, kind = dusk(rand.choice(paints), 0.35), rand.randrange(5)
            body = {
                0: f'<rect x="{-size / 2:.0f}" y="{-size / 2:.0f}" width="{size:.0f}" height="{size:.0f}" fill="{color}"/>',
                1: f'<circle r="{size * 0.52:.0f}" fill="none" stroke="{color}" stroke-width="7"/>',
                2: f'<polygon points="0,{-size * 0.6:.0f} {size * 0.6:.0f},{size * 0.5:.0f} {-size * 0.6:.0f},{size * 0.5:.0f}" fill="{color}"/>',
                3: f'<path d="M{-size:.0f},0l{size / 2:.0f},{-size / 2:.0f}l{size / 2:.0f},{size / 2:.0f}l{size / 2:.0f},{-size / 2:.0f}l{size / 2:.0f},{size / 2:.0f}" fill="none" stroke="{color}" stroke-width="7"/>',
                4: f'<path d="M{-size / 2:.0f},0H{size / 2:.0f}M0,{-size / 2:.0f}V{size / 2:.0f}" stroke="{color}" stroke-width="7"/>',
            }[kind]
            out.append(f'<g transform="translate({x:.0f},{y:.0f}) rotate({rand.uniform(-40, 40):.0f})">{body}</g>')

    out.append(f'<circle cx="2990" cy="480" r="230" fill="{PINK}"/><circle cx="2960" cy="450" r="230" fill="{yellow}" stroke="{CREAM}" stroke-width="10"/>')
    out.append(f'<g fill="{dusk(yellow, 0.16)}"><circle cx="2880" cy="385" r="46"/><circle cx="3035" cy="500" r="62"/><circle cx="2900" cy="560" r="26"/><circle cx="3040" cy="330" r="22"/></g>')

    # A back row, plain and dark.
    x = -60
    while x < width:
        w, h = rand.randrange(200, 380, 20), rand.randrange(520, 860, 20)
        out.append(f'<rect x="{x}" y="{street - h}" width="{w}" height="{h}" fill="#2c2040"/>')
        for wy in range(street - h + 50, street - 420, 84):
            for wx in range(x + 36, x + w - 50, 72):
                if rand.random() < 0.28:
                    out.append(f'<rect x="{wx}" y="{wy}" width="30" height="40" fill="{dusk(yellow, 0.58)}"/>')
        x += w

    # The front row.
    tops, x, last = [], -70, None
    heights = [640, 430, 760, 520, 880, 470, 610, 390, 560, 720, 450, 600]
    kinds = ["flat", "gable", "tank", "steps", "flat", "gable", "saw", "flat", "gable", "steps", "saw", "tank"]
    for at, (h, kind) in enumerate(zip(heights, kinds)):
        w = rand.randrange(300, 400, 10)
        color = rand.choice([c for c in paints if c != last])
        last, wall, y = color, dusk(color, 0.36), street - h
        mid = x + w / 2
        if kind == "gable":
            out.append(shape([(x - 14, y), (mid, y - 150), (x + w + 14, y)], dusk(color, 0.18)))
            out.append(f'<circle cx="{mid:.0f}" cy="{y - 52}" r="24" fill="{yellow}" stroke="{CREAM}" stroke-width="{line}"/>')
        elif kind == "steps":
            out.append(slab(x + 90, y - 110, w - 180, 120, dusk(color, 0.18)) + slab(x + 40, y - 56, w - 80, 66, dusk(color, 0.18)))
        elif kind == "saw":
            third = w / 3
            for tooth in range(3):
                out.append(shape([(x + tooth * third, y), (x + tooth * third, y - 96), (x + (tooth + 1) * third, y)], dusk(color, 0.18), 0))
        elif kind == "tank":
            out.append(slab(mid - 78, y - 200, 156, 120, dusk("#ff9a5c", 0.3)) + shape([(mid - 92, y - 200), (mid, y - 266), (mid + 92, y - 200)], dusk(PINK, 0.2), 0))
            out.append(f'<path d="M{mid - 56:.0f},{y}V{y - 80}M{mid + 56:.0f},{y}V{y - 80}M{mid - 56:.0f},{y - 26}L{mid + 56:.0f},{y - 80}" stroke="{CREAM}" stroke-width="{line}"/>')
        out.append(slab(x, y, w, h, wall, 20))
        if kind in ("flat", "tank"):
            out.append(slab(x - 14, y - 26, w + 28, 34, dusk(color, 0.1), 0))
        # Windows down to the shop front.
        across = 3 if w < 350 else 4
        pitch = w / across
        for wy in range(y + 52, street - 290, 118):
            for col in range(across):
                wx, lit = x + pitch * (col + 0.5) - 27, rand.random() < 0.6
                out.append(slab(wx, wy, 54, 68, yellow if lit else "#2a1e3c", 0, 6))
                out.append(f'<path d="M{wx + 27:.0f},{wy}v68" stroke="{CREAM}" stroke-width="5"/>' if at % 2 else f'<path d="M{wx:.0f},{wy + 30}h54" stroke="{CREAM}" stroke-width="5"/>')
        # The shop: a window, a door and a striped awning.
        out.append(slab(x + 30, street - 178, w - 150, 126, dusk(yellow, 0.08), 0) + slab(x + w - 96, street - 178, 66, 178, dusk(paints[(at + 2) % 6], 0.15), 0))
        out.append(f'<circle cx="{x + w - 46}" cy="{street - 84}" r="6" fill="{CREAM}"/>')
        stripes, other = 8, paints[(at + 3) % 6]
        for stripe in range(stripes):
            sw = (w - 8) / stripes
            sx = x + 4 + stripe * sw
            out.append(f'<path d="M{sx:.0f},{street - 236}h{sw:.1f}v50a{sw / 2:.1f},{sw / 2:.1f} 0 0 1 {-sw:.1f},0Z" fill="{CREAM if stripe % 2 else other}"/>')
        out.append(f'<path d="M{x + 4},{street - 236}h{w - 8}" stroke="{CREAM}" stroke-width="{line}"/>')
        tops.append((mid, y - (6 if kind != "flat" else 26)))
        x += w

    # Pavement and street.
    out.append(f'<rect y="{street}" width="{width}" height="{height}" fill="#3a2c4e"/><rect y="{street}" width="{width}" height="{line}" fill="{CREAM}"/>')
    out.append(f'<rect y="{street + 74}" width="{width}" height="{height}" fill="#241a33"/><rect y="{street + 74}" width="{width}" height="{line}" fill="{CREAM}"/>')
    out.append("".join(f'<rect x="{x}" y="{street + 250}" width="150" height="16" fill="{dusk(yellow, 0.2)}"/>' for x in range(40, width, 300)))

    # Lights and flags, hung across the street from wall to wall.
    def hang(a, b, sag, flags):
        (ax, ay), (bx, by) = a, b
        point = lambda t: (ax + (bx - ax) * t, ay + (by - ay) * t + sag * 4 * t * (1 - t))
        rope = " ".join("{:.0f},{:.0f}".format(*point(t / 40)) for t in range(41))
        text = [f'<polyline points="{rope}" fill="none" stroke="{CREAM}" stroke-width="5"/>']
        count = max(4, round(math.hypot(bx - ax, by - ay) / (74 if flags else 88)))
        for at in range(1, count):
            x, y = point(at / count)
            color = paints[at % len(paints)]
            if flags:
                text.append(f'<path d="M{x - 25:.0f},{y:.0f}h50l-25,52Z" fill="{color}" stroke="{CREAM}" stroke-width="5"/>')
            else:
                text.append(f'<circle cx="{x:.0f}" cy="{y + 20:.0f}" r="40" fill="{color}" fill-opacity="0.16"/><circle cx="{x:.0f}" cy="{y + 20:.0f}" r="14" fill="{color}" stroke="{CREAM}" stroke-width="5"/>')
        return "".join(text)

    for at, (a, b, sag, flags) in enumerate(((0, 2, 130, False), (2, 4, 170, True), (4, 6, 190, False), (6, 9, 230, True), (9, 11, 150, False))):
        out.append(hang((tops[a][0], tops[a][1] + 40), (tops[b][0], tops[b][1] + 40), sag, flags))

    # A food truck, and people made of blocks.
    tx, ty = 2470, street + 40
    out.append(slab(tx, ty - 330, 560, 280, dusk(AQUA, 0.12), 20) + slab(tx + 560, ty - 230, 150, 180, dusk(AQUA, 0.12), 20) + slab(tx + 588, ty - 206, 92, 74, yellow, 0))
    out.append(slab(tx + 60, ty - 250, 330, 118, yellow, 0) + slab(tx + 40, ty - 128, 370, 22, dusk(PINK, 0.1), 0))
    for stripe in range(8):
        out.append(f'<path d="M{tx + 50 + stripe * 44},{ty - 290}h44v44a22,22 0 0 1 -44,0Z" fill="{CREAM if stripe % 2 else PINK}"/>')
    out.append(f'<path d="M{tx + 50},{ty - 290}h352" stroke="{CREAM}" stroke-width="{line}"/>')
    out.append(f'<circle cx="{tx + 480}" cy="{ty - 210}" r="42" fill="{PINK}" stroke="{CREAM}" stroke-width="{line}"/><circle cx="{tx + 480}" cy="{ty - 210}" r="15" fill="{dusk(AQUA, 0.12)}" stroke="{CREAM}" stroke-width="6"/>')
    for wx in (tx + 120, tx + 590):
        out.append(f'<circle cx="{wx}" cy="{ty - 44}" r="52" fill="{shade}" stroke="{CREAM}" stroke-width="{line}"/><circle cx="{wx}" cy="{ty - 44}" r="16" fill="{CREAM}"/>')

    def person(x, foot, tall, shirt, legs, skin, pose):
        u = tall / 10
        arms = {"up": f"M{x - 1.3 * u:.0f},{foot - 6.2 * u:.0f}l{-1.5 * u:.0f},{-2.6 * u:.0f}M{x + 1.3 * u:.0f},{foot - 6.2 * u:.0f}l{1.5 * u:.0f},{-2.6 * u:.0f}",
                "wave": f"M{x - 1.3 * u:.0f},{foot - 6.2 * u:.0f}l{-1.4 * u:.0f},{2 * u:.0f}M{x + 1.3 * u:.0f},{foot - 6.2 * u:.0f}l{1.7 * u:.0f},{-2.4 * u:.0f}",
                "down": f"M{x - 1.4 * u:.0f},{foot - 6.2 * u:.0f}l{-0.7 * u:.0f},{2.7 * u:.0f}M{x + 1.4 * u:.0f},{foot - 6.2 * u:.0f}l{0.7 * u:.0f},{2.7 * u:.0f}"}[pose]
        limb = lambda color, thick: f'<path d="{arms}" fill="none" stroke="{color}" stroke-width="{thick:.0f}"/>'
        return (f'<rect x="{x - 1.6 * u + 10:.0f}" y="{foot - 0.2 * u:.0f}" width="{3.6 * u:.0f}" height="12" fill="{shade}"/>' + limb(CREAM, u * 0.7 + 9) + limb(skin, u * 0.7)
                + slab(x - 1.2 * u, foot - 3.4 * u, 1.0 * u, 3.4 * u, legs, 0, 5) + slab(x + 0.2 * u, foot - 3.4 * u, 1.0 * u, 3.4 * u, legs, 0, 5)
                + slab(x - 1.5 * u, foot - 6.8 * u, 3.0 * u, 3.6 * u, shirt, 0, 5) + slab(x - 1.05 * u, foot - 9.2 * u, 2.1 * u, 2.1 * u, skin, 0, 5))

    skins = ["#f2c49b", "#c98d62", "#8d5a3c", "#e3a877", "#6e4530"]
    for at, x in enumerate((330, 520, 640, 1010, 1180, 1330, 1720, 1890, 2060, 2300, 3330, 3470, 3650)):
        shirt = paints[(at * 2 + at // 3) % 6]
        out.append(person(x + rand.uniform(-20, 20), street + 150 + rand.uniform(-46, 40), rand.uniform(150, 196), shirt, dusk(paints[(at + 4) % 6], 0.55), skins[at % 5], ("up", "wave", "down", "up", "wave")[at % 5]))

    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}">
<rect width="100%" height="100%" fill="{PLUM}"/>
{"".join(out)}
</svg>"""
