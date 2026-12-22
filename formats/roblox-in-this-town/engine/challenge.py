"""The dare and the camera that will catch it. Coordinates are local to the start arch."""

from street import *
from stickers import composite
from PIL import ImageFilter


def startset(f, name):
    w = setstreet(f, name, START)
    spectators(w, f, START)
    return w, w.root.at(0, 0, START, ry=180)


def fromstart(w):
    w.eye = v(-w.eye[0], w.eye[1], START - w.eye[2])
    w.aim = v(-w.aim[0], w.aim[1], START - w.aim[2])
    return w


def sparkle(n, u, s=0.4):
    if not 0 < u < 1:
        return
    q = n.at(rz=-22 + 37 * u, s=s * sin(u * pi) ** 0.66)
    for k in range(4):
        b = q.at(rz=k * 90)
        b.draw(
            "tri", 0, 0.443, 0, 0.286 if k % 2 else 0.344, 0.937 if k % 2 else 1.31, 0.04, "ffe68b", "glow"
        )
        b.draw(
            "tri",
            0,
            0.325,
            0.025,
            0.159 if k % 2 else 0.221,
            0.766 if k % 2 else 0.942,
            0.03,
            "fffff6",
            "glow",
        )
    q.ball(0, 0, 0, 0.319, 0.325, 0.093, "fffcd7", "glow", detail="pearl")


def star_sweep(n, f, born, span, amount=1):
    for j in range(7):
        a = j * 2.39
        r = 1.311 + (j % 3) * 0.214
        sparkle(
            n.at(cos(a) * r * amount, sin(a) * r * amount, 0.14),
            (f - born - 0.085 * j * span) / (0.46 * span),
            (0.16 + 0.064 * (j % 3)) * amount,
        )


@lru_cache(None)
def versus():
    w = World()
    b = w.root
    for side in (-1, 1):
        m = b.at(0.56 * side, side * 0.126, rz=-5)
        m.box(0, 0, 0, 0.85, 1.479, 0.158, "1f3458", "plastic", r=0.077)
        m.box(0, 0, 0.079, 0.778, 1.404, 0.034, ("0d9dfa" if side < 0 else "df4da6"), "lit", r=0.015)
    b.tile(0, 0, 0.133, 1.54, 2.77, icon("bolt", "16213d"), "panel")
    b.tile(0, 0, 0.154, 1.244, 2.39, icon("bolt", "ffbd22"), "panel")
    for s in (-1, 1):
        for j in (-1, 1):
            word(
                b,
                0.044 * s,
                -0.013 + j * 0.05,
                0.175,
                1.592,
                0.87,
                "VS",
                "151931",
                font="Anton-Regular.ttf",
                pad=0.01,
            )
    word(b, 0, -0.013, 0.191, 1.608, 0.87, "VS", "ffffff", font="Anton-Regular.ttf", pad=0.01)
    return w.finish()


def faceoff(f):
    w, n = startset(f, "The challenge")
    s = sm(f, 341, 370)
    lift = hang(f, 347, 22)
    h = pulse(f, 351, 358, 375)
    hit = sm(f, 368, 384)
    u = sm(f, 360, 374)
    g = sm(f, 379, 391)
    hero = actor(
        n,
        "hero",
        -1.837 - 0.31 * u,
        0.047 + 0.42 * hang(f, 360, 13),
        -0.83,
        -3 + 37 * u,
        t=f / 30,
        mood="smug" if f < 361 else "huh" if f < 378 else "proud",
        head=(-6 + 9 * s, 10 + 13 * s - 26 * hit, -9 * u + 15 * g),
        body=(4 - 14 * u + 16 * hit, 8 + 5 * u, -3 + 8 * u - 6 * g),
        arms=[
            (-8 - 54 * u + 36 * hit, -8, -4 - 10 * u),
            (-21 - 21 * u - 43 * hit, -14, 5 + 19 * u - 16 * hit),
        ],
        legs=[(3 - 9 * u, 0, -1), (-3 - 7 * u, 0, 5)],
        blink=359 <= f < 361,
    )
    a = actor(
        n,
        "gran",
        2.207 + 2.633 * (1 - s),
        0.049 + lift * 0.99,
        -1.068 - 0.647 * (1 - s),
        -46 + 18 * u,
        t=f / 30,
        legwear=slippers(),
        body=(5 + 9 * h + 5 * g, -7 + 10 * hit, -4 + 8 * h - 4 * g),
        head=(-2 - 8 * h - 8 * g, -5 - 4 * g, 6 * hit - 9 * h),
        arms=[(-45 - 76 * s + 35 * hit, 17, -8 - 12 * h), (-12 - 23 * h - 21 * hit, -3, 15 + 11 * h)],
        legs=[(-29 * h, 0, -7 * h - 3), (51 * h, 2, 2 + 8 * h)],
        mood="pleased" if f < 365 else "smug",
        blink=366 <= f < 368,
    )
    chips(n, (2.25, 0.134, -0.82), f - 367, "f690e0", r=0.86, seed=113)
    z = pop(f, 380, 388, 1.028) * (1 - sm(f, 396, 401))
    if z > 0.001:
        b = n.at(0, 3.231, 1.886, rz=-17 + 21 * z, s=0.868 * z)
        b.paste(versus())
        star_sweep(b, f, 383, 18, 0.83)
    rail(
        w,
        f,
        [
            (345, -1.173, 4.728, 7.344, -1.718, 3.744, -0.807, 52.27, -3.548),
            (353, -0.084, 5.72, 10.031, -0.379, 3.442, -0.754, 54.246, -1.8),
            (363, 0.787, 6.767, 12.284, 0.547, 3.633, -0.762, 57.85, 3.662),
            (373, 1.281, 6.738, 13.859, 0.176, 3.436, -0.739, 58.41, 2.445),
            (385, 0.087, 4.829, 12.644, 0.013, 3.35, -0.369, 56.18, -2.337),
            (395, -0.376, 4.687, 12.436, 0.047, 3.334, -0.639, 56.857, -3.019),
            (401, -0.583, 4.556, 11.897, 0.044, 3.127, -0.516, 56.624, -2.015),
        ],
    )
    kick(w, f, 367, 0.138)
    kick(w, f, 385, 0.107)
    w.meta["base"] = 0.748
    return fromstart(w)


@lru_cache(None)
def prizepc(loaded=True):
    w = World()
    q = w.root
    q.box(0, 1.154, 0, 6.163, 2.31, 2.678, "173053", "plastic", r=0.143)
    q.box(0, 1.151, 1.344, 5.966, 2.047, 0.096, "22416e", "plastic", r=0.047)
    q.box(0, 2.271, 0, 6.482, 0.245, 2.929, MUSTARD, "metal", r=0.084)
    q.box(0, 2.392, 0, 6.363, 0.143, 2.821, "ffedaf", "plastic", r=0.054)
    q.box(0, 0.177, 0, 6.543, 0.295, 2.982, OCEAN, "plastic", r=0.104)
    for i in (-1, 1):
        q.tile(i * 2.183, 1.297, 1.418, 0.891, 0.863, icon("star", "ffe58b"), "panel")
    word(q, 0, 1.236, 1.415, 2.447, 1.352, "1st", "ffd24b", font="Anton-Regular.ttf")
    if not loaded:
        return w.finish()
    monitor(
        q.at(-0.684, 0, -0.14, ry=180),
        x=0,
        y=4.208,
        z=0,
        w=4.079,
        mode="brand",
        ry=180,
        base=2.435,
        accent="2df5ff",
    )
    keyboard(q, x=-0.73, y=2.539, z=0.722, accent="23fcf2")
    mouse(q, x=1.033, y=2.474, z=0.714, accent="2de7ff")
    p = q.at(2.139, 2.453, 0.029, ry=-12)
    p.box(0, 1.494, 0, 1.146, 3.01, 1.889, "172342", "metal", r=0.077)
    for s in (-1, 1):
        p.box(0, 1.497, s * 0.951, 1.089, 2.896, 0.059, "14203a", "plastic", r=0.026)
        p.box(0.544 * s, 1.49, 0.011, 0.061, 2.676, 1.631, "32627f", "glass", r=0.026)
        for j in range(3):
            y = 0.584 + 0.889 * j
            col = ["3afffe", "a06aff", "fc41af"][j]
            p.cyl(0, y, 1.014, 0.811, 0.042, "0c142a", "plastic", rx=90)
            p.hoop(0, y, 1.053, 0.355, col, "lit")
            p.cyl(0, y, 1.056, 0.203, 0.052, col, "lit", rx=90)
            for k in range(6):
                b = p.at(0, y, 1.046, rz=60 * k)
                b.box(0, 0.201, 0, 0.054, 0.178, 0.028, "29527b", "plastic", rz=23)
            p.box(0.583 * s, y, 0.102, 0.02, 0.082, 1.153, col, "lit", r=0.007)
    return w.finish()


def offer(f):
    if f < 415:
        w, n = startset(f, "First one")
        u = pop(f, 400, 410, 1.2)
        r = actor(
            n,
            "gran",
            2.23,
            0.044,
            -1.124,
            -29 + 16 * u,
            t=f / 30,
            legwear=slippers(),
            arms=[(-79 - 34 * u, 15 + 13 * u, -14), (-25, 7, 13 + 7 * u)],
            body=(3 + 2 * u, 7, -4 + 6 * u),
            head=(-4 + 3 * u, 0, 4 - 11 * u),
            mood="smug",
            speak=speak(f, 9),
        )
        rail(
            w,
            f,
            [
                (401, 0.443, 5.624, 6.662, 2.064, 3.824, -0.644, 49.94, 1.631),
                (411, 1.131, 4.697, 5.647, 2.033, 4.051, -0.558, 46.84, -2.874),
                (415, 0.797, 4.742, 6.211, 1.97, 4.042, -0.612, 48.618, -2.964),
            ],
        )
        w.meta["base"] = 0.753
        return fromstart(w)
    w = setstreet(f, "City Hall" if f < 434 else "First prize", 0)
    n = w.root
    spectators(w, f, 0)
    p = n.at(0, 0.176, -12.668)
    p.paste(prizepc())
    if f < 434:
        rail(
            w,
            f,
            [
                (415, 2.957, 8.483, 27.661, 0.017, 8.984, -10.433, 57.882, 3.375),
                (427, 0.116, 8.32, 17.245, 0, 8.442, -13.511, 56.159, -2.981),
                (434, -1.245, 6.724, 12.029, 0, 5.737, -12.887, 55.913, -3.841),
            ],
        )
        w.meta["shutter"] = 0.17
        w.meta["base"] = 0.763
    else:
        z = (f - 434) / 31
        rail(
            w,
            f,
            [
                (434, -2.478, 5.046, 2.469, -0.11, 3.289, -12.621, 51.264, 3.918),
                (441, -0.658, 4.124, -0.447, 0.101, 3.313, -12.421, 52.678, -1.179),
                (453, 1.133, 3.613, -1.032, 0.053, 3.266, -12.928, 54.859, -1.934),
                (465, 2.352, 4.385, -0.696, 0.03, 3.372, -12.598, 54.471, 2.635),
            ],
        )
        kick(w, f, 439, 0.154)
        for j in range(8):
            a = 2.39 * j
            sparkle(
                p.at(3.256 * cos(a), 3.774 + 2.115 * sin(a), 1.232),
                (f - 434 - j * 2.78) / 11,
                0.33 + 0.17 * (j % 2),
            )
        w.meta["base"] = 0.771
    return w


def dare(f):
    w, n = startset(f, "Bunny slippers" if f < 523 else "Scared?")
    t = f / 30
    down = sm(f, 476, 493)
    h = pulse(f, 491, 498, 509)
    a = actor(
        n,
        "hero",
        -2.147,
        0.027,
        -0.831,
        21,
        t=t,
        mood="huh" if f < 482 else "grin" if f < 516 else "think",
        body=(4.86 + 9.508 * down, 3, -4.917 + 2.968 * down),
        head=(-5 + 27 * down, 13 - 5 * down, -6 + 7 * down),
        arms=[(-27, 4, -21), (-82 + 58 * down, 17 + 12 * down, 6 + 3 * h)],
        speak=speak(f, 10),
        legs=[(5.18, 7, -3.08), (-4.77, -4, 4.65)],
        blink=478 <= f < 480,
    )
    lift = pulse(f, 499, 506, 518)
    tilt = sm(f, 522, 535)
    gran = actor(
        n,
        "gran",
        2.226,
        0.027,
        -1.084,
        -16,
        t=t,
        legwear=slippers(),
        specs=(pop(f, 523, 540, 0.284) if f >= 523 else None),
        body=(5.65 + 5.741 * tilt, -3, 4 - 9 * tilt),
        head=(4 - 13 * tilt, -9 + 7 * tilt, 7 - 13.53 * tilt),
        arms=[
            (-18 - 7 * tilt, 4, -7),
            (-11 - 131 * pulse(f, 523, 535, 548), -9 + 21 * pulse(f, 523, 535, 548), 11 - 3 * tilt),
        ],
        legs=[(-1 - 18 * lift, -8, -2 - 6 * lift), (1, 8, 2)],
        mood="smile" if f < 523 else "smug" if f < 540 else "wink",
        blink=535.5 <= f < 537.5,
        speak=speak(f, 11),
    )
    if f < 493:
        w.scene = "Grandma?!"
        rail(
            w,
            f,
            [
                (465, 0.354, 4.931, 7.155, -1.884, 3.708, -0.297, 47.908, 2.04),
                (476, -0.556, 5.721, 6.113, -1.901, 3.729, -0.346, 48.768, -3.115),
                (486, -0.702, 4.88, 6.735, -1.471, 3.325, -0.042, 49.65, -2.349),
                (493, 0.939, 2.513, 6.107, 1.782, 1.482, -0.241, 55.461, 4.72),
            ],
        )
        w.meta["base"] = 0.744
        if f > 485:
            w.meta["shutter"] = 0.24
    elif f < 523:
        rail(
            w,
            f,
            [
                (493, 1.199, 2.036, 4.479, 2.062, 0.951, -0.894, 52.711, 3.321),
                (498, 1.108, 2.153, 3.912, 2.049, 0.807, -0.817, 53.174, -4.451),
                (505, 0.738, 2.648, 4.267, 1.88, 0.865, -0.55, 54.132, -1.829),
                (514, 1.175, 2.287, 3.854, 2.036, 0.791, -0.764, 53.719, 1.387),
                (523, 1.756, 2.141, 3.626, 2.079, 0.744, -0.83, 53.27, 3.666),
            ],
        )
        kick(w, f, 503, 0.061)
        for i, k in enumerate([496, 503, 510]):
            leg = gran["legs"][i % 2]
            sparkle(leg.at((-0.436 if not i % 2 else 0.456), -1.207, 1.049), (f - k) / 10, 0.168)
        w.meta["base"] = 0.777
    else:
        h = gran["head"]
        sparkle(h.at(0.277, 0.146, 0.724), (f - 539) / 10, 0.43)
        sparkle(h.at(-0.287, 0.193, 0.724), (f - 543) / 9, 0.269)
        rail(
            w,
            f,
            [
                (523, 0.169, 5.514, 6.215, 2.025, 3.916, -0.52, 49.683, 3.966),
                (532, 0.936, 4.537, 5.535, 2.077, 4.122, -0.411, 46.029, 2.419),
                (542, 1.482, 4.141, 4.272, 2.191, 4.391, -0.29, 43.142, -3.172),
                (552, 1.857, 4.23, 4.412, 2.143, 4.363, -0.26, 43.561, -2.149),
            ],
        )
        w.meta["base"] = 0.789
    return fromstart(w)


def camera(n, rec=True):
    n.box(0, 0, 0, 1.176, 0.72, 0.487, "152038", "plastic", r=0.074)
    n.box(0.371, 0.024, 0.141, 0.406, 0.753, 0.442, "2a314b", "plastic", r=0.068)
    n.box(-0.086, 0.378, -0.012, 0.543, 0.238, 0.308, OCEAN, "plastic", r=0.05)
    n.box(-0.086, 0.401, 0.159, 0.372, 0.128, 0.088, "fff5d5", "lit", r=0.021)
    for i, (dia, col) in enumerate(
        [
            (0.612, "353e57"),
            (0.547, "de435b"),
            (0.543, "0d1323"),
            (0.465, "50637c"),
            (0.402, "14223a"),
            (0.346, "0766a6"),
        ]
    ):
        n.cyl(-0.102, 0.015, 0.259 + 0.052 * i, dia, 0.062, col, "plastic" if i != 5 else "glass", rx=90)
    n.ball(-0.143, 0.094, 0.544, 0.103, 0.08, 0.019, "73f7ff", "lit", detail="pearl")
    n.cyl(0.447, 0.213, 0.385, 0.074, 0.042, "ff333c" if rec else "ae182b", "glow", rx=90)


def marshalf(f, n):
    t = f / 30
    flag = sm(f, 561, 574)
    anticipate = pulse(f, 555, 561, 569)
    stand = n.at(-0.119, 2.226, -0.937)
    stand.box(0, -1.124, 0, 3.369, 2.178, 2.226, OCEAN, "plastic", r=0.09)
    stand.box(0, -0.106, 0, 3.508, 0.19, 2.453, "ffb730", "metal", r=0.052)
    checker(stand.at(0, -0.416, 1.116), 3.261, 0.429, 15, 2)
    stand.tile(0, -1.318, 1.131, 1.207, 1.21, icon("paw", "ffc45a"), "panel")
    p = stand.at(-0.435, 0.025, 0, rx=-5 + 10 * flag, rz=5 - 11 * flag)
    grip = stand.at(0.607 + 0.423 * flag, 0.734 + 0.381 * anticipate + 0.153 * (1 - flag), 0.906)
    cat(
        p,
        t,
        mood="locked" if f < 574 else "happy",
        head=(3 + 8 * flag, 8 + 6 * flag, -8 + 18 * flag),
        paw=-55,
        tailSide=-1,
        pad=grip.pos(),
        blink=570 <= f < 572,
        bite=0.38 * flag,
    )
    q = grip.at(0, 0.137, 0.111, rz=19 - 76 * flag + 8 * anticipate - 4 * hang(f, 574, 9), ry=5 + 9 * flag)
    q.cyl(0, 1.028, 0, 0.099, 3.69, OCEAN, "metal", k="stick")
    q.ball(0, 2.927, 0, 0.207, 0.22, 0.21, "ffbd24", "metal", detail="pearl")
    for j in range(7):
        a = j / 7.0
        b = q.at(
            0.184 + j * 0.351,
            2.17 + 0.053 * sin(t * 19 - j * 0.681),
            0.123 * sin(t * 14 + j * 0.784),
            ry=13 * cos(j * 0.91 + f * 0.42),
            rz=-6 * cos(t * 19 - j * 0.68),
        )
        for k in range(4):
            b.box(
                0, (k - 1.5) * 0.381, 0, 0.38, 0.384, 0.047, MILK if (k + j) % 2 else OCEAN, "cloth", r=0.005
            )
    camera(stand.at(-0.598, 0.472, 1.133, rx=3.24, ry=-9, s=1.009))


def takeoff(n, f):
    p = sm(f, 586, 601)
    d = pulse(f, 598, 605, 610)
    a = actor(
        n,
        "hero",
        -1.816,
        0.121 + 0.137 * d,
        -1.063 + 0.641 * p,
        5,
        t=f / 30,
        body=(9 + 21 * p + 10 * d, 7, -6 + 5 * p),
        arms=[(-39 - 59 * p, 2, -9), (13 + 39 * p, 11, 6)],
        legs=[(5 + 37 * p, 3, -4), (-4 - 19 * p, 5, 4)],
        head=(-11 - 24 * p + 6 * d, -4, 6 - 4 * p),
        mood="smile" if f < 594 else "evil",
        blink=592 <= f < 594,
    )
    b = actor(
        n,
        "gran",
        2.16,
        0.037,
        -0.995,
        -4,
        t=f / 30,
        legwear=slippers(),
        specs=1,
        arms=[(-16, 0, -6), (-16, 5, 8)],
        head=(6 - 3 * p, -18 + 6 * p, 4.281),
        mood="pleased" if f < 598 else "proud",
        blink=596 <= f < 598,
    )
    return a, b


def frame(f):
    if f < 401:
        return faceoff(f)
    if f < 465:
        return offer(f)
    if f < 552:
        return dare(f)
    w, n = startset(f, "Kevin waves" if f < 585 else "Ready")
    if f < 585:
        marshalf(f, n.at(6.617, 0, 2.766))
        rail(
            w,
            f,
            [
                (552, 0.327, 5.193, 8.196, 0.29, 3.666, -0.408, 51.627, 3.293),
                (562, 0.679, 5.417, 8.962, 0.444, 3.478, -0.129, 53.071, 1.384),
                (573, -0.293, 4.167, 8.837, 0.814, 3.089, -0.202, 55.296, -4.072),
                (585, 0.206, 4.077, 8.329, 0.662, 3.222, -0.11, 55.207, 3.793),
            ],
        )
        shift(w, 6.617, 0, 2.766)
        kick(w, f, 573, 0.102)
        w.meta["base"] = 0.786
    else:
        takeoff(n, f)
        rail(
            w,
            f,
            [
                (585, -1.01, 5.375, 13.414, 0, 3.871, -0.501, 57.27, 1.33),
                (593, -0.468, 3.257, 10.966, -0.261, 3.154, -0.091, 59.731, -2.64),
                (602, -1.164, 3.18, 6.591, -1.472, 3.591, 0.639, 57.512, -4.29),
                (610, -1.407, 3.58, 5.529, -1.562, 3.441, 0.976, 54.04, -3.63),
            ],
        )
        w.meta["base"] = 0.776
    return fromstart(w)
