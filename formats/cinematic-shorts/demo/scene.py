"""One egg too many. World units in metres, angles in degrees, time in seconds."""

from functools import lru_cache
from math import cos, pi, sin

from engine.scene import World, grid, lathe, path4, pulse, sine, sm, tube

CREAM = "fff4d9"
COPPER = "e89147"
COCOA = "421c28"
INK = "211322"


def sculpt():
    lathe(
        "cs:cheeks",
        [
            (-0.535, 0),
            (-0.52, 0.16),
            (-0.48, 0.29),
            (-0.42, 0.4),
            (-0.32, 0.51),
            (-0.22, 0.56),
            (-0.12, 0.568),
            (0.02, 0.555),
            (0.15, 0.55),
            (0.29, 0.517),
            (0.4, 0.45),
            (0.49, 0.32),
            (0.55, 0.16),
            (0.56, 0),
        ],
        64,
    )
    lathe(
        "cs:apron",
        [
            (-0.65, 0),
            (-0.63, 0.43),
            (-0.56, 0.45),
            (-0.12, 0.4),
            (0.17, 0.43),
            (0.27, 0.4),
            (0.35, 0.25),
            (0.37, 0),
        ],
        40,
    )
    lathe(
        "cs:plate",
        [
            (0, 0),
            (0, 0.32),
            (0.025, 0.355),
            (0.044, 0.46),
            (0.09, 0.54),
            (0.102, 0.53),
            (0.1, 0.49),
            (0.055, 0.395),
            (0.047, 0.3),
            (0.047, 0),
        ],
        56,
    )
    tube(
        "cs:brow",
        path4((-0.115, 0, 0), (-0.06, 0.04, 0.021), (0.06, 0.046, 0.017), (0.11, 0, 0), 10),
        [0.003, 0.013, 0.021, 0.024, 0.024, 0.023, 0.021, 0.017, 0.012, 0.002],
        10,
    )
    tube(
        "cs:curl",
        path4((0.31, 0.49, 0.25), (0.13, 0.33, 0.62), (-0.42, 0.47, 0.54), (-0.53, 0, 0.24), 16),
        [
            0.04,
            0.095,
            0.134,
            0.15,
            0.154,
            0.151,
            0.146,
            0.14,
            0.133,
            0.125,
            0.11,
            0.09,
            0.078,
            0.055,
            0.029,
            0.002,
        ],
        14,
        ratio=0.75,
    )
    for sign in (-1, 1):
        # Both halves share the same zigzag seam. Reverse polar traversal on the lid.
        rows = []
        for i in range(19):
            u = i / 18 if sign < 0 else 1 - i / 18
            row = []
            for j in range(97):
                a = j * pi / 48
                seam = 0.105 * (1 - abs(j % 12 - 6) / 3)
                phi = u * seam + (1 - u) * sign * pi / 2
                r = cos(phi) * (0.32 - 0.045 * sin(phi))
                row.append(
                    [
                        r * sin(a),
                        0.412 * sin(phi),
                        r * cos(a),
                        cos(phi) * sin(a),
                        sin(phi),
                        cos(phi) * cos(a),
                        j / 96,
                        u,
                    ]
                )
            rows.append(row)
        grid("cs:shell" + str(sign), rows)


sculpt()


@lru_cache(maxsize=1)
def bakery():
    world = World()
    n = world.root
    n.box(0, 0.925, 1, 7, 0.15, 1.52, "c98055", "timber", r=0.045)
    n.box(0, 0.68, 1, 7, 0.33, 1.42, "167776", "cloth")
    n.box(0, 0.85, 1.717, 7, 0.02, 0.018, COPPER, "brass")
    n.box(0, 2, -3.14, 12, 8, 0.09, "e9d8bd", "wall")
    for j in range(9):
        for i in range(-9, 10):
            n.box(
                i * 0.53 + (j % 2) * 0.265,
                0.28 + j * 0.36,
                -3.07,
                0.52,
                0.352,
                0.08,
                ("86bdb4", "87c9b9", "a4d8c6")[(j * 5 + i * 7) % 3],
                "ceramic",
                r=0.012,
            )
    for y in (1.43, 2.77):
        n.box(0, y, -2.76, 9, 0.095, 0.59, "c48255", "timber")
        for i in range(-5, 6):
            jar = n.at(i * 0.72, y + 0.049, -2.78, s=0.85 + 0.14 * cos(i * 4 + y))
            jar.cyl(0, 0.261, 0, 0.39, 0.52, ("ffe7bb", "ec7c63", "286373")[i % 3], "ceramic")
            jar.cyl(0, 0.516, 0, 0.42, 0.071, COPPER, "brass")
            jar.ball(0, 0.575, 0, 0.1, 0.095, 0.1, "623738", "timber")
            jar.ball(0, 0.28, 0.192, 0.21, 0.16, 0.018, CREAM, "rubber")
            jar.hoop(0, 0.28, 0.204, 0.055, "b64037", "silk")
    for i in (-1, 1):
        n.line((i * 1.14, 2.65, -2.57), (i * 1.14, 2.35, -2.57), 0.048, "8c5338", "timber")
        n.cyl(i * 1.14, 2.12, -2.57, 0.54, 0.093, COPPER, "metal", rx=90)
        n.hoop(i * 1.14, 2.12, -2.51, 0.255, "ffce89", "metal", k="wire")
        n.line((i * 1.14, 2.58, -2.57), (i * 1.14, 2.58, -3), 0.062, COPPER, "brass")
        jar = n.at(i * 1.04, 1, 1.16)
        jar.cyl(0, 0.215, 0, 0.378, 0.42, "ffd871" if i > 0 else "4baaa7", "ceramic")
        jar.cyl(0, 0.425, 0, 0.408, 0.054, CREAM, "ceramic")
        jar.ball(0, 0.477, 0, 0.1, 0.09, 0.1, COPPER, "brass")
        for k in range(6):
            jar.ball(0.19 * sin(k), 0.2, 0.19 * cos(k), 0.06, 0.064, 0.06, CREAM)
    for i in range(-7, 8):
        y = 3.65 + 0.24 * cos(i * 0.8)
        n.line((i * 0.55, 4.6, -2), (i * 0.55, y, -2), 0.016, COCOA)
        n.ball(i * 0.55, y, -2, 0.14, 0.18, 0.14, "ffd795", "lit")
    for i in range(36):
        n.ball(
            0.5 + 0.39 * sin(i * 31),
            1.006,
            1.61 + 0.083 * cos(i * 9),
            0.022,
            0.013,
            0.032,
            CREAM,
            "rubber",
            detail="pearl",
        )
    n.at(0, 1, 1).mesh("cs:plate", "226880", "ceramic")
    n.hoop(0, 1.1, 1, 0.524, "ffcb73", "brass", rx=90, k="wire")
    return world.finish()


def eyes(n, blink, gaze, iris="147277"):
    for side in (-1, 1):
        socket = n.at(side * 0.22, -0.047, 0.424, ry=side * 18, s=(1, max(0.055, 1 - blink), 1))
        socket.ball(0, 0.004, -0.016, 0.339, 0.391, 0.163, COCOA, "rubber")
        socket.ball(0, 0, 0, 0.328, 0.376, 0.18, "fffaeb", "ceramic")
        if blink < 0.87:
            pupil = socket.at(-side * 0.029 + gaze[0], gaze[1], 0.076)
            pupil.ball(0, 0, 0, 0.236, 0.273, 0.076, INK, "plastic_gloss")
            pupil.ball(0, -0.004, 0.012, 0.221, 0.252, 0.073, iris, "plastic_gloss")
            pupil.ball(0, 0.008, 0.031, 0.173, 0.21, 0.06, "130f21", "plastic_gloss")
            pupil.ball(-0.042, 0.059, 0.059, 0.065, 0.065, 0.018, "fff8e4", "lit")
            pupil.ball(0.043, -0.043, 0.058, 0.024, 0.026, 0.014, "dffbff", "lit")


def baker(n, t, p, hatch, acting):
    a, b, c, d = acting["surprise"]
    startle = pulse(t, a, b, b + 0.69) + pulse(t, hatch, hatch + 0.23, hatch + 0.8)
    shock = sm(t, a, b) - sm(t, c, d)
    speak = max((pulse(t, x - 0.09, x, x + 0.12) for x in acting["syllables"]), default=0)
    lean = 0.09 * sm(t, 0.75, 1.4) - 0.16 * startle
    peek = sm(t, *acting["peek"])
    n = n.at(
        -0.238 * peek, 1.58 + 0.015 * sine(t, 0.7) + 0.07 * startle, lean, ry=-4 + 9 * peek, rz=8 * peek
    )
    n.at(s=(1, 1, 0.79)).mesh("cs:apron", p["apron"], "fabric")
    n.cyl(0, 0.427, 0, 0.36, 0.34, p["skin"], "skin")
    n.ball(0, 0.357, 0.02, 0.73, 0.179, 0.62, "d83930", "silk")
    n.ball(0.115, 0.305, 0.332, 0.164, 0.147, 0.152, "f04637", "silk")
    n.ball(0.19, 0.178, 0.336, 0.134, 0.265, 0.09, "cc3624", "silk", rz=28)
    for side in (-1, 1):
        n.line((side * 0.27, 0.285, 0.243), (side * 0.24, -0.11, 0.32), 0.068, "ffcf85", "cloth")
        n.ball(side * 0.24, -0.086, 0.334, 0.073, 0.073, 0.034, COPPER, "brass")
        elbow = (side * (0.565 + 0.16 * startle), -0.297 + 0.21 * startle, 0.283)
        lift = 0.47 * startle + 0.11 * shock + 0.33 * sm(t, 4.8, 5.25)
        hand = (side * (0.546 + 0.17 * shock), -0.305 + lift, 0.745 - 0.22 * lift)
        n.ball(side * 0.381, 0.124, 0.047, 0.259, 0.256, 0.26, CREAM, "fabric")
        n.line((side * 0.35, 0.185, 0), elbow, 0.244, CREAM, "fabric")
        n.ball(*elbow, 0.267, 0.233, 0.248, CREAM, "fabric")
        n.line(elbow, hand, 0.174, p["skin"], "skin")
        n.ball(*hand, 0.231, 0.243, 0.23, p["skin"], "skin")
        n.ball(
            hand[0] - side * 0.088, hand[1] + 0.064, hand[2] + 0.03, 0.115, 0.132, 0.124, p["skin"], "skin"
        )
    head = n.at(
        0.05 * sine(t, 0.47),
        0.967 + 0.037 * sine(t, 1.58),
        0.04,
        rx=10 + 8 * shock - 16 * startle - 6 * sm(t, c, d),
        ry=6 + 7 * sine(t, 0.52) - 13 * peek,
        rz=4 * sine(t, 0.7) - 12 * pulse(t, 2, 2.35, 2.94) + 9 * startle,
    )
    head.at(s=(1, 1, 0.855)).mesh("cs:cheeks", p["skin"], "skin")
    head.ball(0, 0.142, -0.139, 1.218, 1.12, 0.996, p["hair"], "rubber")
    head.mesh("cs:curl", p["hair"], "rubber")
    head.ball(0.399, 0.3, 0.294, 0.307, 0.605, 0.281, p["hair"], "rubber", rz=34)
    for side in (-1, 1):
        head.ball(0.554 * side, -0.13, 0, 0.173, 0.242, 0.178, p["skin"], "skin")
        head.hoop(0.591 * side, -0.248, 0.053, 0.058, "ffba47", "brass", k="fat")
        head.ball(side * 0.359, -0.215, 0.364, 0.152, 0.073, 0.031, "ee795e", "rubber", ry=side * 38)
        for k in range(3):
            x = 0.324 + 0.038 * k
            head.ball(
                side * x,
                -0.218 + 0.018 * (k % 2),
                0.383 - 0.03 * k,
                0.018,
                0.018,
                0.018,
                "993d2b",
                "rubber",
            )
        head.at(
            side * 0.228,
            0.164 + 0.029 * shock + 0.018 * side,
            0.467,
            ry=side * 24,
            rz=side * (8 - 17 * shock),
        ).mesh("cs:brow", COCOA, "rubber")
    blink = max((pulse(t, x - 0.07, x, x + 0.084) for x in acting["blink"]), default=0)
    eyes(head, blink, (0.013 * sine(t, 1.45) - 0.035 * sm(t, c, d), -0.032 + 0.032 * sm(t, c, d)))
    head.ball(0, -0.19, 0.483, 0.13, 0.098, 0.101, "ec8057", "skin")
    mouth = head.at(0, -0.319, 0.423, rx=22)
    mouth.ball(0, 0, 0, 0.211 - 0.1 * shock, 0.039 + 0.073 * shock + 0.104 * speak, 0.046, COCOA, "rubber")
    if speak > 0.18:
        mouth.ball(
            0, -0.026, 0.018, (0.115 - 0.043 * shock) * speak, 0.036 * speak, 0.014, "ff786d", "rubber"
        )
    hat = head.at(-0.035, 0.538, -0.064, rz=6 + 3 * startle)
    hat.cyl(0, 0.057, 0, 0.879, 0.222, CREAM, "fabric")
    hat.cyl(0, 0.007, 0, 0.889, 0.044, p["apron"], "cloth")
    for i in range(7):
        a = i * 2 * pi / 7
        hat.ball(
            0.323 * cos(a), 0.25, 0.312 * sin(a), 0.529, 0.443 + 0.071 * cos(a), 0.498, CREAM, "fabric"
        )
    hat.ball(0, 0.306, 0, 0.75, 0.509, 0.72, CREAM, "fabric")


def hatchling(root, age, p):
    rise = sm(age, 0, 0.32)
    jump = pulse(age, 0.02, 0.26, 0.56)
    wobble = pulse(age, -1.69, -1.42, -0.97) + pulse(age, -0.48, -0.13, 0.14)
    pivot = root.at(0, 1.46, 1, rz=9 * wobble * sine(age, 4.7))
    pivot.mesh("cs:shell-1", "ffefd1", "rubber")
    pivot.at(0, 0.456 * rise + 0.46 * jump, 0, rz=rise * 13 + 11 * jump).mesh(
        "cs:shell1", "ffefd1", "rubber"
    )
    for k in range(11):
        a = k * 2 * pi / 11
        pivot.ball(0.324 * sin(a), -0.064, 0.317 * cos(a), 0.039, 0.042, 0.039, "dd9b62", "rubber")
    if age <= 0:
        return
    flap = sine(age, 4.7) * (0.22 + 0.78 * jump)
    bird = pivot.at(
        0,
        -0.226 + 0.387 * rise + 0.148 * jump,
        0,
        rz=4 * sine(age, 1.2),
        ry=12 * sine(age, 0.75),
        s=0.1 + 0.9 * rise,
    )
    bird.ball(0, -0.08, 0, 0.549, 0.56, 0.52, p["chick"], "fabric")
    bird.ball(0, 0.094, 0, 0.665, 0.559, 0.565, p["chick"], "fabric")
    for side in (-1, 1):
        wing = bird.at(0.23 * side, -0.061, 0, rz=side * (22 + 55 * flap))
        wing.ball(0.085 * side, -0.07, 0, 0.159, 0.299, 0.202, "ff991e", "fabric", rz=side * 33)
        bird.ball(side * 0.219, 0.023, 0.202, 0.095, 0.049, 0.043, "ff754d", "rubber", ry=side * 32)
    eyes(bird.at(0, 0.137, 0.031, s=0.57), pulse(age, 0.41, 0.48, 0.56), (0, 0.013), "633436")
    chirp = pulse(age, 0.65, 0.73, 0.87) + pulse(age, 0.94, 1.02, 1.24)
    bird.ball(0, 0.023, 0.278, 0.154, 0.072, 0.169, "ff7521", "rubber")
    bird.ball(0, -0.014 - 0.044 * chirp, 0.274, 0.125, 0.052, 0.135, "df4310", "rubber", rx=23 * chirp)
    if age < 0.87:
        pivot.light(0, 0.43, 0.48, "ffd34b", 2, 3 * jump)
        for k in range(19):
            a = k * 2.4
            r = 0.29 + age * (0.49 + 0.26 * sin(k))
            y = 0.2 + (1.85 + 0.52 * cos(k)) * age - 2.85 * age**2
            if y > -0.35 and abs(r * sin(a)) > 0.24:
                pivot.at(
                    r * sin(a), y, r * cos(a), rz=k + age * 224, s=0.068 * (1 - sm(age, 0.35, 0.87))
                ).ball(0, 0, 0, 0.48, 1.8, 0.48, "ffdc66", "lit", detail="pearl")


def scene(t, edit):
    w = World()
    w.extend(bakery())
    w.hue = "room"
    w.shadow = (0, 2, 0, 8)
    light = edit["lighting"]
    w.sun = light["sun"]
    w.root.light(*light["key"])
    w.root.light(*light["rim"])
    baker(w.root, t, edit["palette"], edit["hatch"], edit["acting"])
    hatchling(w.root, t - edit["hatch"], edit["palette"])
    return w
