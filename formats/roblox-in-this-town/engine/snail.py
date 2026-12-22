"""Race-day props. +Z is forward and the origin of the snail is on the ground."""

from functools import lru_cache
from math import cos, sin, pi
from stage import World, clamp, lathe, tube, path4, grid, unit, v, ellipsoid
from art import icon, label

MINT = "4ce8a9"
LIME = "8ef99c"
LINING = "fff6d2"
INK = "1c1130"
PINK = "ff539f"
BLUSH = "ff8690"
RIM = "e3384b"
GOLD = "ffb823"
# Local coordinates for a line from the snail's chest to a slipper's heel.
TOW = (0.0, 0.41, 1.155)
HEEL = (0.0, -1.697, -0.691)


def _oval(name, profile, taper=0):
    """Rounded rectangular sections with softer shoulders than a short bevel."""
    shape = []
    for j in range(48):
        a = j * pi / 24.0
        x, z = sin(a), cos(a)
        x, z = abs(x) ** 0.44 * (1 if x > 0 else -1), abs(z) ** 0.44 * (1 if z > 0 else -1)
        shape.append((x * (1.0 - taper * (1.0 - z) ** 2.0), z))
    p = [[v(x * width, h, z * length) for x, z in shape] for h, width, length in profile]
    rows = []
    for k, row in enumerate(p):
        ring = []
        for j, pt in enumerate(row):
            a = row[(j + 1) % 48] - row[j - 1]
            b = p[min(len(p) - 1, k + 1)][j] - p[max(k - 1, 0)][j]
            no = unit(v(a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]))
            ring.append([*pt, *no, j / 48, k / (len(p) - 1)])
        rows.append(ring + [ring[0]])
    grid(name, rows)


def _forms():
    ellipsoid("ss_eye", 40, 24)
    _oval(
        "ss_tread",
        [
            (0, 0.001, 0.001),
            (0, 0.372, 1.167),
            (0.016, 0.417, 1.211),
            (0.056, 0.443, 1.242),
            (0.096, 0.443, 1.242),
            (0.146, 0.41, 1.22),
            (0.166, 0.001, 0.001),
        ],
        0.073,
    )
    _oval(
        "ss_foot",
        [
            (0.082, 0.001, 0.001),
            (0.085, 0.397, 1.154),
            (0.114, 0.466, 1.206),
            (0.181, 0.502, 1.216),
            (0.249, 0.477, 1.186),
            (0.292, 0.415, 1.130),
            (0.340, 0.334, 0.939),
            (0.341, 0.001, 0.001),
        ],
        0.073,
    )
    _oval(
        "ss_band",
        [
            (-0.086, 0.001, 0.001),
            (-0.086, 0.43, 0.325),
            (-0.075, 0.471, 0.363),
            (-0.051, 0.496, 0.383),
            (0.051, 0.496, 0.383),
            (0.075, 0.471, 0.363),
            (0.086, 0.435, 0.325),
            (0.086, 0.001, 0.001),
        ],
    )
    _oval(
        "ss_stripe",
        [(-0.021, 0.001, 0.001), (-0.021, 0.498, 0.387), (0.021, 0.498, 0.387), (0.021, 0.001, 0.001)],
    )
    # The spiral has a real rounded profile. Both sides of the house have relief.
    profile = [
        (-0.54, 0),
        (-0.54, 0.544),
        (-0.52, 0.614),
        (-0.458, 0.683),
        (-0.365, 0.739),
        (-0.22, 0.775),
        (0, 0.793),
        (0.22, 0.775),
        (0.365, 0.739),
        (0.458, 0.683),
        (0.52, 0.614),
        (0.54, 0.544),
        (0.54, 0),
    ]
    lathe("ss_house", profile, 40)
    path, widths = [], []
    for i in range(89):
        f = i / 88
        a = -pi * 0.86 + 3.56 * pi * f
        r = 0.021 + 0.485 * f
        path.append((r * cos(a), r * sin(a), 0.551))
        widths.append(0.041 + 0.021 * f)
    tube("ss_spiral", path, widths, 10)
    for name, p in {
        "grin": [(-0.216, 0.054, 0), (-0.073, -0.123, 0.009), (0.116, -0.080, 0.009), (0.220, 0.082, 0)],
        "smug": [(-0.184, 0.006, 0), (-0.061, -0.074, 0.009), (0.132, -0.058, 0.009), (0.204, 0.079, 0)],
        "boom": [(-0.576, 0.695, 0), (-0.65, 0.27, 0.11), (-0.55, 0.14, 0.455), (-0.304, 0.035, 0.443)],
    }.items():
        curve = path4(*p, 16)
        tube("ss_" + name, curve, [0.018 if name == "boom" else 0.020 for _ in curve], 8)
    ribbon = path4(
        (0.048, 0.101, 0.027), (0.216, 0.171, 0.037), (0.417, 0.302, 0.044), (0.411, 0.248, -0.113), 13
    )
    ribbon += path4(
        (0.411, 0.248, -0.113), (0.415, 0.237, -0.161), (0.399, 0.214, -0.277), (0.31, 0.18, -0.411), 8
    )[1:]
    tube("ss_ribbon", ribbon, [0.026] * len(ribbon), 10, front=(0, 1, 0), ratio=2.21)
    path = [(0.626 * cos(i * pi / 28), 0.637 + sin(i * pi / 28) * 0.503, -0.018) for i in range(29)]
    tube("ss_headphones", path, [0.052] * len(path), 8, ratio=1.46)


_forms()


@lru_cache(None)
def _shell():
    w = World()
    n = w.root
    n.at(rz=90).mesh("ss_house", "ff7533", "plastic")
    for s in (-1, 1):
        a = n.at(ry=90 * s)
        a.hoop(0, 0, 0.445, 0.655, RIM, "plastic")
        a.hoop(0, 0, 0.508, 0.591, GOLD, "plastic", k="wire")
        a.at(s=(s, 1, 1)).mesh("ss_spiral", LINING, "plastic")
        a.ball(s * 0.021 * cos(-pi * 0.86), 0.021 * sin(-pi * 0.86), 0.552, 0.082, 0.082, 0.082, LINING)
        a.ball(s * 0.506 * cos(pi * 2.7), 0.506 * sin(pi * 2.7), 0.551, 0.124, 0.124, 0.124, LINING)
    return w.finish()


@lru_cache(None)
def _cans():
    w = World()
    n = w.root
    n.mesh("ss_headphones", "20243e", "plastic")
    n.at(0, 0.026, -0.013, s=(1.03, 1.014, 0.68)).mesh("ss_headphones", GOLD, "plastic")
    for s in (-1, 1):
        n.cyl(s * 0.574, 0.594, 0, 0.445, 0.164, INK, "cloth", rz=90)
        n.cyl(s * 0.662, 0.594, 0, 0.410, 0.128, "20243e", "plastic", rz=90)
        n.cyl(s * 0.736, 0.594, 0, 0.357, 0.041, "38daff", "lit", rz=90)
        n.cyl(s * 0.767, 0.594, 0, 0.291, 0.041, "142348", "metal", rz=90)
        n.tile(s * 0.793, 0.594, 0, 0.22, 0.22, icon("bolt", GOLD), "panel", ry=s * 90)
    n.at(0, 0, 0.032).mesh("ss_boom", "242442", "metal")
    n.box(-0.304, 0.035, 0.475, 0.155, 0.112, 0.119, "201b34", "cloth", rz=-8, r=0.042)
    n.ball(-0.31, 0.038, 0.538, 0.03, 0.03, 0.012, GOLD, "lit", detail="pearl")
    return w.finish()


@lru_cache(None)
def _medal():
    w = World()
    m = w.root
    for s in (-1, 1):
        m.at(s=(s, 1, 1)).mesh("ss_ribbon", "ef324c", "cloth")
    m.hoop(0, 0.141, 0.029, 0.067, "ffc333", "metal", k="fat")
    m.cyl(0, -0.015, 0.042, 0.474, 0.081, "d9780f", "metal", rx=90)
    m.cyl(0, -0.015, 0.087, 0.436, 0.043, GOLD, "metal", rx=90)
    m.hoop(0, -0.015, 0.111, 0.192, "ffe986", "metal", k="wire")
    m.tile(0, -0.013, 0.115, 0.298, 0.205, label("#1", "572119", ar=1.46, padding=0), "print")
    return w.finish()


def snail(n, t=0.0, *, mood="smile", head=0.0, cans=False, medal=False, blink=False, speed=0.0):
    """Call on a node placed at floor level. Head is yaw in degrees, t is in seconds."""
    n.world.meta.setdefault("faces", []).append(("Snail", mood, blink))
    speed = clamp(speed)
    wave = sin(t * 4.8)
    stride = sin(t * 19.0)
    bob = 0.014 * wave + 0.029 * stride * speed
    foot = n.at(0, 0, 0.003, s=(1.0 + 0.014 * speed * stride, 1, 0.944 - 0.008 * speed * stride))
    foot.mesh("ss_tread", "1ba88e", "plastic")
    foot.mesh("ss_foot", MINT, "plastic")
    n.box(0, 0.353, 0.579, 0.804, 0.421, 1.059, MINT, "plastic", rx=-11, r=0.168)
    n.box(0, 0.419, 0.925, 0.622, 0.258, 0.487, LIME, "plastic", rx=-14, r=0.127)
    for s in (-1, 1):
        for i in range(4):
            d = (0.071, 0.102, 0.069, 0.078)[i]
            foot.ball(
                s * (0.381, 0.425, 0.449, 0.470)[i],
                0.188 + 0.008 * sin(18 * t + i) * speed,
                -0.784 + i * 0.324,
                d * 0.67,
                d,
                d * 1.41,
                LIME,
                "plastic",
                detail="pearl",
            )
    shell = n.at(
        0, 1.026 + bob * 0.63, -0.376, rx=1.2 * wave + speed * 3.1 * stride, rz=-1.24 * speed * stride
    )
    shell.paste(_shell())
    n.box(0, 0.5 + bob / 2, 0.703, 0.65, 0.455, 0.575, MINT, "plastic", rx=12, r=0.182)
    h = n.at(0, 0.803 + bob, 0.804, rx=-2.0 - speed * 2.7, ry=head, rz=1.7 * wave + speed * 1.7 * stride)
    h.mark("Snail", (0, 0.398, 0.129), 1.205)
    h.box(0, 0, 0, 0.939, 0.568, 0.722, MINT, "plastic", r=0.176)
    h.at(0, 0.244, 0).mesh("ss_band", "f53a4c", "cloth")
    h.at(0, 0.251, 0).mesh("ss_stripe", "fff1cd", "cloth")
    for s in (-1, 1):
        base = (s * 0.213, 0.167, 0.028)
        end = (
            s * 0.277 + 0.019 * sin(6.7 * t + s),
            0.663 + 0.026 * sin(5 * t + s) + 0.03 * speed * stride,
            0.075,
        )
        h.line(base, end, 0.164, MINT, "plastic")
        e = h.at(*end, ry=s * 9)
        e.ball(0, 0, 0, 0.493, 0.528, 0.471, "2eb886", "plastic", detail="ss_eye")
        if blink or (mood == "wink" and s > 0):
            e.ball(0, 0.009, 0.031, 0.469, 0.476, 0.442, MINT, "plastic", detail="ss_eye")
            e.line((-0.146, 0.014, 0.235), (0, 0.045, 0.268), 0.045, INK, "eye")
            e.line((0.146, 0.014, 0.235), (0, 0.045, 0.268), 0.045, INK, "eye")
        else:
            e.ball(0, 0.02, 0.055, 0.459, 0.494, 0.459, "fffcef", "plastic", detail="ss_eye")
            surprised = mood in ("stun", "gasp", "shock", "huh")
            d = 0.177 if surprised else 0.306
            iris = e.at(-s * 0.024, 0.017, 0.217)
            iris.ball(0, 0, 0, d, d * 1.185, 0.247, INK, "eye", detail="ss_eye")
            iris.ball(
                -d * 0.17, d * 0.228, 0.106, d * 0.288, d * 0.291, 0.031, "fffafa", "lit", detail="pearl"
            )
            if not surprised:
                iris.ball(0.056, -0.064, 0.109, 0.044, 0.044, 0.022, "bdf5ff", "lit", detail="pearl")
            if mood in ("smug", "proud", "wink", "locked", "evil"):
                e.box(
                    0,
                    0.207,
                    0.19,
                    0.278,
                    0.047,
                    0.063,
                    INK,
                    "eye",
                    rz=(20 if s < 0 or mood == "locked" else -6) * s,
                    r=0.023,
                )
        h.ball(0.293 * s, 0.035, 0.350, 0.154, 0.082, 0.041, BLUSH, "plastic")
    if mood in ("stun", "gasp", "shock", "huh"):
        h.ball(0, -0.048, 0.36, 0.158, 0.18, 0.035, INK, "eye")
    else:
        h.at(0, -0.047, 0.365).mesh(
            "ss_smug" if mood in ("smug", "proud", "wink", "locked", "evil") else "ss_grin", INK, "eye"
        )
    if cans:
        h.at(0, 0, -0.052, s=(0.98, 1.0, 1.0)).paste(_cans())
    if medal:
        n.at(0, 0.346, 1.174, rx=-9).paste(_medal())
    return n.at(*TOW)


@lru_cache(None)
def slippers():
    """Hip-local legwear for actor(..., 'gran', legwear=slippers())."""
    w = World()
    n = w.root
    n.box(0, -0.788, 0, 0.986, 1.576, 0.985, "51365c", "cloth", r=0.022)
    n.box(0, -1.337, 0, 0.995, 0.153, 0.998, "714472", "cloth")
    n.box(0, -1.903, 0.172, 0.991, 0.194, 1.492, "d93488", "plastic", r=0.085)
    n.box(0, -1.811, 0.182, 0.996, 0.092, 1.498, "fff3d3", "cloth", r=0.042)
    n.box(0, -1.646, 0.169, 0.992, 0.403, 1.494, PINK, "cloth", r=0.151)
    n.box(0, -1.49, 0.022, 0.998, 0.159, 1.141, "ff98ba", "cloth", r=0.071)
    n.ball(0, -1.674, -0.559, 0.282, 0.289, 0.294, LINING, "cloth", detail="pearl")
    n.tile(0, -2.003, 0.279, 0.682, 0.782, icon("paw", "ff8dbd"), "print", rx=90)
    a = n.at(0, -1.537, 0.794, rx=-27)
    a.box(0, 0, 0, 0.932, 0.668, 0.578, "ff6bab", "cloth", r=0.222)
    for s in (-1, 1):
        ear = a.at(s * 0.202, 0.437, 0.028, rx=-8, rz=-s * 13)
        ear.box(0, 0.094, 0, 0.198, 0.623, 0.173, "ff5ca0", "cloth", r=0.087)
        ear.box(0, 0.118, 0.074, 0.116, 0.445, 0.054, "ffc0cf", "cloth", r=0.027)
        a.ball(s * 0.197, 0.052, 0.283, 0.102, 0.137, 0.06, "401638", "eye")
        a.ball(s * 0.198 - 0.016, 0.077, 0.313, 0.031, 0.035, 0.01, LINING, "lit", detail="pearl")
        a.ball(s * 0.287, -0.045, 0.262, 0.111, 0.067, 0.044, "ff3778", "plastic")
        a.ball(s * 0.076, -0.086, 0.283, 0.188, 0.155, 0.102, "fff4de", "cloth")
        a.line((0, -0.058, 0.344), (s * 0.056, -0.112, 0.338), 0.017, "571537", "eye")
    a.draw("tri", 0, -0.034, 0.341, 0.11, 0.079, 0.039, "852147", "plastic", rz=180)
    return w.finish()
