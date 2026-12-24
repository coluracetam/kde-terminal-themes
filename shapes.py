"""Frames with round, cut or square corners, in the nine tiles that Plasma and KWin stretch.

A corner is ("round" | "cut" | "square", size). A line is (from, to, paint), in pixels in
from the outer edge. A paint is the SVG attributes that color it.
"""
import math

CORNERS = ("topleft", "topright", "bottomleft", "bottomright")


def rim(corner, inset, w, h):
    """The edge of a top left tile, `inset` in from the outside, from its foot to its right end."""
    kind, size = corner
    if kind == "round" and size > inset:
        pull = (size - inset) * (1 - 0.5523) + inset
        return [(inset, h), (inset, size), ((inset, pull), (pull, inset), (size, inset)), (w, inset)]
    if kind == "cut" and size > inset * (2 - math.sqrt(2)):
        end = size + inset * (math.sqrt(2) - 1)
        return [(inset, h), (inset, end), (end, inset), (w, inset)]
    return [(inset, h), (inset, inset), (w, inset)]


def is_curve(step):
    return isinstance(step[0], tuple)


def back(line):
    """The same line, walked from its other end."""
    ends = [step[-1] if is_curve(step) else step for step in line]
    out = [ends[-1]]
    for at in range(len(line) - 1, 0, -1):
        step = line[at]
        out.append((step[1], step[0], ends[at - 1]) if is_curve(step) else ends[at - 1])
    return out


def trace(line, place, start="M"):
    out = []
    for at, step in enumerate(line):
        points = step if is_curve(step) else (step,)
        letter = "C" if is_curve(step) else ("L" if at else start)
        out.append(letter + " ".join("{:g},{:g}".format(*(round(v, 3) for v in place(*p))) for p in points))
    return "".join(out)


def mirror(name, w, h):
    """Turns a top left tile's coordinates into those of the corner called `name`."""
    return lambda x, y: (w - x if "right" in name else x, h - y if "bottom" in name else y)


def block(x, y, w, h, paint):
    return f'<rect x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}" {paint}/>' if w > 0 and h > 0 else ""


def tile(name, corners, w, h, face, lines):
    """One tile of a frame: its face, then its lines."""
    if name in CORNERS:
        place = mirror(name, w, h)
        out = f'<path d="{trace(rim(corners[name], 0, w, h) + [(w, h)], place)}Z" {face}/>' if face else ""
        for near, far, paint in lines:
            ring = trace(rim(corners[name], near, w, h), place) + trace(back(rim(corners[name], far, w, h)), place, "L")
            out += f'<path d="{ring}Z" {paint}/>'
        return out
    out = block(0, 0, w, h, face) if face else ""
    for near, far, paint in lines:
        out += {
            "top": lambda: block(0, near, w, far - near, paint), "bottom": lambda: block(0, h - far, w, far - near, paint),
            "left": lambda: block(near, 0, far - near, h, paint), "right": lambda: block(w - far, 0, far - near, h, paint),
        }.get(name, str)()
    return out


def outline(corner, w, h, inset=0):
    """A whole closed shape with the same corner four times, or one per corner."""
    corners = corner if isinstance(corner, dict) else dict.fromkeys(CORNERS, corner)
    out = ""
    for at, name in enumerate(("topleft", "topright", "bottomright", "bottomleft")):
        half = rim(corners[name], inset, w / 2, h / 2)
        # Clockwise all the way round, so every second corner is walked backwards.
        half = half if name in ("topleft", "bottomright") else back(half)
        shift = (w / 2 if "right" in name else 0, h / 2 if "bottom" in name else 0)
        flip = mirror(name, w / 2, h / 2)
        out += trace(half, lambda x, y: (flip(x, y)[0] + shift[0], flip(x, y)[1] + shift[1]), "L" if at else "M")
    return out + "Z"


def falloff(prefix, color, strength, size, corner, hollow):
    """A soft shadow: one gradient for each side, and one for each corner that follows its curve.

    `hollow` keeps it out from behind the frame, for a frame you can see through.
    """
    steps = [(i / 8, strength * (1 - i / 8) ** 2) for i in range(9)]

    def stops(start):
        out = f'<stop offset="{start:.4f}" stop-color="{color}" stop-opacity="0"/>' if hollow and start else ""
        return out + "".join(f'<stop offset="{start + at * (1 - start):.4f}" stop-color="{color}" stop-opacity="{a:.4f}"/>' for at, a in steps)

    reach = size + corner
    sides = {"top": (0, size, 0, 0), "bottom": (0, 0, 0, size), "left": (size, 0, 0, 0), "right": (0, 0, size, 0)}
    middles = {"topleft": (reach, reach), "topright": (0, reach), "bottomleft": (reach, 0), "bottomright": (0, 0)}
    return "".join(
        f'<linearGradient id="{prefix}-{k}" gradientUnits="userSpaceOnUse" x1="{a}" y1="{b}" x2="{c}" y2="{d}">{stops(0)}</linearGradient>'
        for k, (a, b, c, d) in sides.items()
    ) + "".join(
        f'<radialGradient id="{prefix}-{k}" gradientUnits="userSpaceOnUse" cx="{x}" cy="{y}" r="{reach}">{stops(corner / reach)}</radialGradient>'
        for k, (x, y) in middles.items()
    )
