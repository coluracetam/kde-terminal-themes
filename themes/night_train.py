"""Night Train: a carriage at night, in deep green paint, brass trim and lamplight."""
import math
import random


def buttons(k, kind):
    """Brass rivets that light up under the pointer."""
    hot = k.DANGER if kind == "close" else k.ACCENT
    return {
        "active": (k.ACCENT, None, k.mix(k.PANEL, k.ACCENT, 0.55)),
        "inactive": (k.MUTED, None, k.mix(k.CARD, k.MUTED, 0.35)),
        "hover": (k.PAGE, hot, hot),
        "pressed": (k.PAGE, k.mix(hot, k.PAGE, 0.3), k.mix(hot, k.PAGE, 0.3)),
        "deactivated": (k.mix(k.PANEL, k.MUTED, 0.45), None, k.mix(k.PANEL, k.MUTED, 0.2)),
    }


THEME = {
    "ID": "NightTrain", "NAME": "Night Train", "HUE": "Carriage green and brass",
    "ABOUT": "Carriage green, brass trim and lamplight",
    "darker": ["#0b1a15", "#0f231c", "#153026", "#1b3b2f"],
    "TEXT": "#f1e6cb", "TEXT2": "#d2c39f", "MUTED": "#b9af90",
    "ACCENT": "#dcab4e", "DANGER": "#f5967f", "SUCCESS": "#93cf8d", "WARNING": "#f2bd63", "PRO": "#8ec6d6", "CONFLICT": "#e59a68",
    "BRIGHT": "#fff8e6", "FUNCTION": "#f0d9a0", "TINT": 0.08,
    "ON_ACCENT": {"Inactive": "#3a2a08", "Link": "#0c2f4a", "Negative": "#5c1204", "Neutral": "#432a00", "Positive": "#0d3a16"},
    # Terminal colors 1 to 6. Cyan sits between the blue and the green.
    "ANSI": ["DANGER", "SUCCESS", "ACCENT", "PRO", "#cfa0c0", "#86cbb4"],
    "FONT": "Noto Sans", "TITLE_FONT": "Noto Serif", "TITLE_WEIGHT": 600,
    "PICTURE": "jpg",
    "PAD": 26, "TITLE": 22, "EDGE_Y": 6, "EDGE_X": 10, "GAP": 6, "SIDE": 4, "FOOT": 6,
    "SHAPE": {
        "corner": ("round", 7),
        "button_corner": ("round", 9),
        # Dark edge, brass, paint, then a thin second line of brass.
        "popup": [(0, 1, "PAGE", 1), (1, 2, "ACCENT", 0.85), (4, 5, "ACCENT", 0.28)], "margin": 3,
        "window": [(0, 1, "#050d0a", 1), (1, 2, "ACCENT", 0.9), (3, 4, "ACCENT", 0.3)],
        "window_dim": [(0, 1, "#050d0a", 1), (1, 2, "ACCENT", 0.35)],
        "rule": (1, "ACCENT", 0.3),
        "popup_shadow": ("soft", 16, 0.6), "shadow": ("soft", 26, 0.65), "glow": ("WARNING", 0.14),
        "buttons": buttons,
    },
}


def wallpaper(k, width, height):
    """A lit train on a viaduct, over a river valley under a low moon."""
    rand = random.Random(1883)
    ground, rail = 1290, 1180           # foot of the far hills, and the deck of the viaduct
    out = []

    def ridge(base, swing, waves, phase, color, foot=height, rough=0.0):
        points = []
        for x in range(0, width + 24, 24):
            t = x / width * math.tau
            y = base + swing * (0.6 * math.sin(t * waves + phase) + 0.3 * math.sin(t * waves * 2.3 + phase * 2) + 0.1 * math.sin(t * waves * 6 + phase))
            points.append(f"{x},{y + rand.uniform(-rough, rough):.0f}")
        return f'<polygon points="0,{foot} {" ".join(points)} {width},{foot}" fill="{color}"/>'

    for _ in range(420):
        x, y = rand.random() * width, rand.random() ** 1.5 * 1000
        out.append(f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{rand.choice((1, 1.3, 1.6, 2.2)):g}" fill="{k.TEXT}" fill-opacity="{rand.uniform(0.12, 0.7) * (1 - y / 1250):.2f}"/>')
    mx, my = 2960, 470
    out.append(f'<circle cx="{mx}" cy="{my}" r="620" fill="url(#halo)"/><circle cx="{mx}" cy="{my}" r="112" fill="#f3e3b8"/>')
    out.append(f'<g fill="#d9c48f" fill-opacity="0.5"><circle cx="{mx - 34}" cy="{my - 28}" r="26"/><circle cx="{mx + 30}" cy="{my + 22}" r="36"/><circle cx="{mx + 38}" cy="{my - 44}" r="13"/><circle cx="{mx - 40}" cy="{my + 42}" r="14"/></g>')
    out.append(ridge(930, 110, 1.3, 0.4, "#15382f"))
    out.append(f'<rect y="860" width="{width}" height="300" fill="url(#mist)"/>')
    out.append(ridge(1060, 90, 1.9, 2.2, "#0f2c25"))
    out.append(f'<rect y="1000" width="{width}" height="330" fill="url(#mist)" opacity="0.8"/>')
    out.append(ridge(1200, 60, 2.4, 4.6, "#0b221c"))

    # The river, with the moon and the windows in it.
    out.append(f'<rect y="{ground + 240}" width="{width}" height="{height}" fill="url(#water)"/>')
    for at in range(70):
        y = ground + 262 + at * 8.5
        reach = 40 + at * 2.6
        for _ in range(2):
            x, w = mx + rand.uniform(-reach, reach), rand.uniform(24, 60 + at * 1.6)
            out.append(f'<rect x="{x - w / 2:.0f}" y="{y:.0f}" width="{w:.0f}" height="3" rx="1.5" fill="#f3e3b8" fill-opacity="{0.42 * (1 - at / 78):.2f}"/>')

    river = len(out)                    # the train's light goes in here, behind the piers

    # The viaduct: one span between two piers, again and again.
    span, pier, deep = 330, 58, ground + 330
    arches = [f"M0,{rail}H{width}V{deep}H0Z"]
    x = -90
    while x < width:
        left, right, top = x + pier, x + span, rail + 74
        r = (right - left) / 2
        arches.append(f"M{left},{deep}V{top + r}A{r},{r} 0 0 1 {right},{top + r}V{deep}Z")
        x += span
    out.append(f'<path d="{"".join(arches)}" fill="url(#stone)" fill-rule="evenodd"/>')
    out.append(f'<rect y="{rail - 14}" width="{width}" height="16" fill="#17352b"/><rect y="{rail - 14}" width="{width}" height="2.5" fill="{k.ACCENT}" fill-opacity="0.45"/>')
    x = -90
    while x < width:
        out.append(f'<rect x="{x - 8}" y="{rail + 60}" width="{pier + 16}" height="10" fill="#1a3b30"/><rect x="{x - 14}" y="{deep - 26}" width="{pier + 28}" height="40" fill="#081813"/>')
        x += span

    # The train, engine first, running to the right.
    base = rail - 30
    coach, gap, tall = 560, 20, 128
    engine = 2420
    glow, body, shine = [], [], []
    for car in range(5):
        left = engine - (car + 1) * (coach + gap)
        body.append(f'<path d="M{left},{base}V{base - tall + 22}Q{left},{base - tall} {left + 26},{base - tall}H{left + coach - 26}Q{left + coach},{base - tall} {left + coach},{base - tall + 22}V{base}Z" fill="#1c4636"/>')
        body.append(f'<path d="M{left + 8},{base - tall + 14}Q{left + 14},{base - tall} {left + 30},{base - tall}H{left + coach - 30}Q{left + coach - 14},{base - tall} {left + coach - 8},{base - tall + 14}Z" fill="#2b5a47"/>')
        for y, thick, dim in ((base - 40, 3, 0.95), (base - 30, 1.5, 0.6), (base - 104, 2, 0.75)):
            body.append(f'<rect x="{left}" y="{y}" width="{coach}" height="{thick}" fill="{k.ACCENT}" fill-opacity="{dim}"/>')
        for at in range(9):
            wx = left + 28 + at * 57
            lit = 0.35 if rand.random() < 0.13 else 1
            body.append(f'<rect x="{wx}" y="{base - 96}" width="44" height="48" rx="5" fill="url(#lamp)" fill-opacity="{lit}"/>')
            if lit == 1:
                glow.append(f'<rect x="{wx - 6}" y="{base - 102}" width="56" height="60" rx="8" fill="#ffc65c"/>')
                if rand.random() < 0.55:      # someone by the window
                    px = wx + rand.uniform(13, 31)
                    body.append(f'<path d="M{px - 11:.0f},{base - 48}q1,-15 11,-15t11,15Z" fill="#5a3a12"/><circle cx="{px:.0f}" cy="{base - 69}" r="7" fill="#5a3a12"/>')
                for step in range(9):          # its light on the river
                    w = rand.uniform(18, 50)
                    shine.append(f'<rect x="{wx + 22 - w / 2 + rand.uniform(-9, 9):.0f}" y="{ground + 268 + step * 21 + rand.uniform(-4, 4):.0f}" width="{w:.0f}" height="3" rx="1.5" fill="#ffc65c" fill-opacity="{0.36 * (1 - step / 9.5):.2f}"/>')
        for wx in (left + 70, left + 130, left + coach - 130, left + coach - 70):
            body.append(f'<circle cx="{wx}" cy="{base + 4}" r="19" fill="#07130f" stroke="{k.ACCENT}" stroke-opacity="0.5" stroke-width="2.5"/>')
        body.append(f'<rect x="{left - gap}" y="{base - 18}" width="{gap}" height="8" fill="#07130f"/>')
    e = engine
    body.append(f'<path d="M{e},{base}V{base - 134}H{e + 120}V{base - 92}H{e + 400}Q{e + 424},{base - 92} {e + 424},{base - 58}V{base}Z" fill="#1c4636"/>')
    body.append(f'<rect x="{e - 10}" y="{base - 146}" width="146" height="14" rx="5" fill="#2b5a47"/><rect x="{e + 34}" y="{base - 118}" width="56" height="44" rx="5" fill="url(#lamp)"/>')
    body.append(f'<path d="M{e + 336},{base - 92}l-9,-58h50l-9,58Z" fill="#0c211b"/><rect x="{e + 320}" y="{base - 158}" width="64" height="11" rx="4" fill="{k.ACCENT}"/>')
    body.append(f'<path d="M{e + 184},{base - 92}q0,-32 27,-32t27,32Z" fill="{k.ACCENT}"/><rect x="{e + 262}" y="{base - 108}" width="30" height="18" rx="6" fill="{k.ACCENT}"/>')
    for bx in (e + 140, e + 240, e + 330, e + 405):
        body.append(f'<rect x="{bx}" y="{base - 92}" width="4" height="68" fill="{k.ACCENT}" fill-opacity="0.9"/>')
    body.append(f'<rect x="{e}" y="{base - 26}" width="440" height="5" fill="{k.DANGER}" fill-opacity="0.85"/><path d="M{e + 424},{base + 10}l44,0l-34,-34h-10Z" fill="#0c211b"/>')
    for wx, r in ((e + 60, 26), (e + 136, 36), (e + 222, 36), (e + 308, 36), (e + 384, 21)):
        cy = base + 20 - r
        spokes = "".join(f"M{wx},{cy}L{wx + (r - 4) * math.cos(a * math.pi / 4):.1f},{cy + (r - 4) * math.sin(a * math.pi / 4):.1f}" for a in range(8))
        body.append(f'<circle cx="{wx}" cy="{cy}" r="{r}" fill="#07130f" stroke="{k.ACCENT}" stroke-opacity="0.75" stroke-width="3.5"/><path d="{spokes}" stroke="{k.ACCENT}" stroke-opacity="0.5" stroke-width="2.5"/>')
    body.append(f'<rect x="{e + 126}" y="{base - 4}" width="194" height="7" rx="3.5" fill="{k.TEXT2}"/>')
    lx, ly = e + 434, base - 62
    beam = f'<polygon points="{lx},{ly - 6} {width},{ly - 190} {width},{ly + 120} {lx},{ly + 8}" fill="url(#beam)"/>'
    lamp = f'<circle cx="{lx}" cy="{ly}" r="90" fill="url(#halo2)"/><circle cx="{lx - 2}" cy="{ly}" r="13" fill="#fff3cf"/>'
    # Steam, blown back over the coaches and thinning out.
    puffs = []
    for at in range(46):
        t = at / 45
        px, py = e + 352 - t * 1750, base - 185 - 215 * t ** 0.62 + rand.uniform(-26, 26) * (0.3 + t)
        puffs.append(f'<circle cx="{px:.0f}" cy="{py:.0f}" r="{26 + 92 * t ** 0.8 + rand.uniform(-8, 12):.0f}" fill="#cfe0d2" fill-opacity="{0.20 * (1 - t) ** 1.2 + 0.012:.3f}"/>')
    out.append(f'<g filter="url(#soft)">{"".join(puffs)}</g><g filter="url(#bloom)" opacity="0.75">{"".join(glow)}</g>{beam}{"".join(body)}{lamp}')

    out[river:river] = shine

    # Pines on the near bank.
    def pine(x, foot, tall, color):
        w, shape = tall * 0.21, [f"M{x:.0f},{foot - tall:.0f}"]
        right, left = [], []
        for at in range(1, 8):
            y = foot - tall + tall * 0.93 * at / 7
            reach = w * at / 7
            right += [f"L{x + reach:.0f},{y:.0f}", f"L{x + reach * 0.52:.0f},{y - tall * 0.012:.0f}"]
            left += [f"L{x - reach * 0.52:.0f},{y - tall * 0.012:.0f}", f"L{x - reach:.0f},{y:.0f}"]
        return f'<path d="{shape[0]}{"".join(right)}L{x + 6:.0f},{foot}L{x - 6:.0f},{foot}{"".join(reversed(left))}Z" fill="{color}"/>'

    def bank(x):
        return 1905 + 90 * math.sin(x / width * 5.2 + 0.9) + 40 * math.sin(x / width * 13)

    def grove(count, tall, color, lift):
        for x in sorted((rand.random() * (width + 100) - 50 for _ in range(count)), key=lambda x: rand.random()):
            edge = abs(x / width - 0.52) * 2       # taller toward both sides, so the middle stays open
            out.append(pine(x, bank(x) + 60 - lift, tall * (0.35 + 0.95 * edge ** 1.3) * rand.uniform(0.75, 1.2), color))

    grove(95, 420, "#0a1f19", 50)
    grove(70, 520, "#06140f", 0)
    edge = " ".join(f"{x},{bank(x):.0f}" for x in range(0, width + 40, 40))
    out.append(f'<polygon points="0,{height} {edge} {width},{height}" fill="#06140f"/>')

    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}">
<defs>
<linearGradient id="sky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#06110e"/><stop offset="0.34" stop-color="#0f2c26"/><stop offset="0.56" stop-color="#2a5546"/></linearGradient>
<linearGradient id="mist" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#5c8a70" stop-opacity="0"/><stop offset="0.7" stop-color="#5c8a70" stop-opacity="0.22"/><stop offset="1" stop-color="#5c8a70" stop-opacity="0"/></linearGradient>
<linearGradient id="water" gradientUnits="userSpaceOnUse" x1="0" y1="{ground + 240}" x2="0" y2="{height}"><stop offset="0" stop-color="#1d4337"/><stop offset="0.5" stop-color="#0d251e"/><stop offset="1" stop-color="#07140f"/></linearGradient>
<linearGradient id="stone" gradientUnits="userSpaceOnUse" x1="0" y1="{rail}" x2="0" y2="{deep}"><stop offset="0" stop-color="#1b3f33"/><stop offset="1" stop-color="#0a1e18"/></linearGradient>
<linearGradient id="lamp" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#fff0c0"/><stop offset="1" stop-color="#f7b545"/></linearGradient>
<linearGradient id="beam" gradientUnits="userSpaceOnUse" x1="{lx}" y1="0" x2="{width}" y2="0"><stop offset="0" stop-color="#ffe6a6" stop-opacity="0.5"/><stop offset="0.4" stop-color="#ffe6a6" stop-opacity="0.12"/><stop offset="1" stop-color="#ffe6a6" stop-opacity="0"/></linearGradient>
<radialGradient id="halo"><stop offset="0" stop-color="#f3e3b8" stop-opacity="0.34"/><stop offset="0.3" stop-color="#f3e3b8" stop-opacity="0.12"/><stop offset="1" stop-color="#f3e3b8" stop-opacity="0"/></radialGradient>
<radialGradient id="halo2"><stop offset="0" stop-color="#ffe6a6" stop-opacity="0.8"/><stop offset="1" stop-color="#ffe6a6" stop-opacity="0"/></radialGradient>
<filter id="soft" x="-20%" y="-50%" width="140%" height="200%"><feGaussianBlur stdDeviation="16"/></filter>
<filter id="bloom" x="-10%" y="-100%" width="120%" height="300%"><feGaussianBlur stdDeviation="22"/></filter>
</defs>
<rect width="100%" height="100%" fill="url(#sky)"/>
{"".join(out)}
</svg>"""
