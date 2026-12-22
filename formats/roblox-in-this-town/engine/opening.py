"""The rule. A world record, two passes, and one exception."""

from street import *


def event(w, pos, tag, speed, width, dy=0, ang=0):
    w.markers.append([speed, pos, 0.13, "pin"])
    _, x, y, h, r = project(w)[-1]
    w.meta.setdefault("tags", []).append(
        (tag, speed, clamp(x, 0.013 + width * 0.5, 0.987 - width * 0.5), max(0.102, y + dy), width, ang)
    )


def sweat(n, u):
    for i in range(3):
        t = (u * 0.026 + 0.317 * i) % 1
        s = sin(pi * t) ** 0.66
        a = n.at(
            -0.731 - 0.464 * t, 0.38 - 0.817 * t * t, 0.393 + 0.105 * t, s=0.74 + 0.24 * s, rz=-26 + 42 * t
        )
        a.ball(0, 0, 0, 0.129 * s, 0.184 * s, 0.118 * s, "42d8f6", "plastic")
        a.cyl(0, 0.097 * s, 0, 0.118 * s, 0.17 * s, "3fe2fb", "plastic", k="cone")
        a.ball(-0.025, 0.034 * s, 0.054 * s, 0.036 * s, 0.047 * s, 0.021 * s, "ffffff", "lit", detail="pearl")


def mayor(w, f, aside=False):
    key = 0.0038 * f
    # At full effort, still halfway through the very first stride.
    s = 0.96 - 0.29 * sm(f, 11, 45) - 0.21 * sm(f, 48, 70)
    yaw = 12 + 26 * sm(f, 32, 49) if not aside else 61
    lift = hang(f, 118, 18)
    look = sm(f, 71, 99) * 33
    d = 0.04 + 0.013 * sin(f * 0.74)
    z = 2.94 + 0.0067 * f
    n = w.root
    move = 0.062 * sin(f * 0.587) + 0.037 * sin(f * 1.25)
    a = actor(
        n,
        "mayor",
        -0.024 + 0.028 * sin(f * 0.82),
        0.068 - 0.031 * sm(f, 33, 78),
        z,
        yaw,
        t=f * 0.004,
        mood="sweat" if f < 58 else "proud" if f < 81 else "huh" if f < 116 else "gasp",
        body=(15 + 1.6 * move - 22 * sm(f, 112, 124), -8, 3 + move * 7),
        head=(
            -12 + 6 * move + 25 * sm(f, 73, 93),
            -13 + look - 27 * sm(f, 54, 76) - 22 * sm(f, 118, 130),
            -7 * s + 8 * sm(f, 109, 130),
        ),
        arms=[(-76 * s + move * 17, -9, -14), (53 * s + 5 * move, 13, 16 + 18 * sm(f, 95, 124))],
        legs=[(38 * s, 1, -1.7), (-34 * s, 3, 1.3)],
        hat_motion=(lift * 1.439 + d, 3.8 * sin(f * 0.22) - 24 * lift),
        blink=55.5 <= f < 57.5 or 113 <= f < 115,
    )
    if f < 76:
        sweat(a["head"], f)
    b = a["torso"].at(0, -0.606, 0.671, rz=-4)
    b.box(0, 0, 0, 1.088, 0.68, 0.069, "fff4de", "cloth", r=0.024)
    b.box(0, 0.269, 0.043, 1.071, 0.11, 0.016, SCARLET, "cloth")
    word(b, 0, -0.045, 0.049, 0.817, 0.411, "#1", OCEAN, mat="print", pad=0.012)
    return a


def peloton(w, f):
    heads = []
    for j, (x, z) in enumerate(
        [(-4.176, 1.01), (4.122, 0.681), (-3.886, -4.797), (3.97, -4.681), (-5.824, -6.73), (5.926, -7.21)]
    ):
        p = f * 0.0089 + j * 2.7 + 0.23
        a = actor(
            w.root,
            [1, 0, 3, 8, 7, 9][j],
            x,
            0.072,
            z + 0.006 * f * (0.4 + j * 0.071),
            yaw=4 * sin(p) + 2.5 * x,
            t=f / 192,
            phase=p,
            body=(8 + j * 1.7, 6 * cos(p), 5 * sin(p)),
            head=(-8, 6 * sin(p), 6 * cos(p)),
            arms=[(47 * cos(p), -11, -8 - 6 * sin(p)), (-47 * cos(p), 6, 9 + 4 * sin(p))],
            legs=[(-33 * cos(p), 0, -2), (33 * cos(p), 0, 2)],
            mood=["shout", "sweat", "tired", "angry", "frown", "think"][j],
        )
        heads.append(a["head"])
    return heads


def record(f):
    w = setstreet(f, "No speed", 3, gates=False, cars=False)
    n = w.root
    spectators(w, f, 3, skip=(3, 4))
    a = mayor(w, f)
    heads = peloton(w, f)
    rail(
        w,
        f,
        [
            (0, -0.33, 4.425, 10.657, 0.105, 4.717, 3.471, 47.5, -3.6),
            (11, 0.719, 4.689, 10.47, 0.145, 4.804, 3.692, 47.0, 1.1),
            (18, 1.09, 4.94, 10.74, 0.078, 4.815, 3.586, 48.36, 0.71),
            (33, 1.858, 8.35, 18.75, 0.194, 3.136, 1.299, 55.437, 2.1),
            (43, 2.113, 9.467, 20.44, 0.08, 3.061, 0.879, 55.0, -1.6),
            (53, 3.88, 8.597, 19.65, 0.18, 2.88, 1.168, 54.44, -3.1),
        ],
    )
    kick(w, f, 39, 0.117)
    amount = 0.59 - 0.307 * sm(f, 17, 35) + 0.054 * pulse(f, 38, 41, 52)
    event(w, a["head"].pos(0, 2.292, -0.239), "slow", "0.01", amount, 0.003, -1.5)
    if f >= 28:
        u = pop(f, 27, 35, 1.08)
        for k in (0, 1):
            event(w, heads[k].pos(0, 1.725, 0), "slow", "0.00", 0.205 * u, -0.041, 3 * (-1) ** k)
    w.meta["base"] = 0.753 - 0.049 * sm(f, 19, 37)
    return w


def overtake(f):
    w = setstreet(
        f, "World record" if f < 80 else "Passed" if f < 117 else "Twice", 3, gates=False, cars=False
    )
    n = w.root
    spectators(w, f, 3, skip=(3, 4))
    a = mayor(w, f, True)
    peloton(w, f)
    second = f >= 117
    if not second:
        x = mix(-4.48, 3.21, eased(f, 63, 118))
        z = 5.117 + 0.011 * (f - 69)
        sn = n.at(x, 0.031, z, ry=65, rz=3 * sin(f * 0.39), s=0.89)
        snail(
            sn,
            f / 30,
            mood="smile" if f < 96 else "wink" if f < 104 else "proud",
            head=-32 + 9 * sin(f * 0.224),
            speed=0.85,
        )
        if f < 80:
            rail(
                w,
                f,
                [
                    (53, 4.864, 5.092, 10.032, 0.379, 3.968, 3.492, 48.497, -3.615),
                    (65, 3.198, 4.824, 10.364, 0.164, 4.051, 3.666, 49.57, 0.14),
                    (71, 2.339, 4.546, 10.896, 0.253, 3.997, 3.627, 50.4, 1.26),
                    (80, 1.209, 3.444, 11.882, -0.368, 2.941, 3.814, 52.74, 2.982),
                ],
            )
            w.meta["base"] = 0.739
        else:
            rail(
                w,
                f,
                [
                    (80, 0.218, 2.039, 13.114, -0.817, 2.796, 4.798, 59.9, 3.0),
                    (89, 0.328, 1.741, 12.941, -0.052, 2.686, 4.834, 60.9, -1.9),
                    (100, 2.509, 1.563, 10.049, 1.304, 1.041, 5.594, 50.75, -3.82),
                    (110, 4.117, 1.421, 10.279, 2.917, 1.01, 5.598, 50.47, 1.1),
                    (117, 4.541, 1.446, 10.682, 3.477, 1.031, 5.82, 50.4, 2.74),
                ],
            )
            kick(w, f, 84, 0.086)
            w.meta["base"] = 0.815
        return w
    x = mix(-3.59, 4.093, eased(f, 115, 142))
    z = 7.253 + 0.008 * (f - 117)
    sn = n.at(x, 0.032, z, ry=63, rz=2 * sin(f * 0.49), s=0.824)
    snail(sn, f / 25, mood="proud", head=-37 + 8 * sin(f * 0.31), speed=1)
    # A stem on the shell carries the lap counter like a pennant on a go-kart.
    a = sn.pos(0, 1.591, -0.36)
    q = n.at(*a, ry=4, rz=9 + 2.7 * sin(0.41 * f))
    q.cyl(0, 0.681, 0, 0.047, 1.627, OCEAN, "metal", k="stick")
    board(q, -0.242, 1.453, -0.018, 1.931, 0.826, "LAP 2", SCARLET, "ffffef", OCEAN, th=0.051)
    gust(n, x, 0.052, z, f, direction=68, amt=0.72, col="ffef9a", travel=0.55, scale=0.4)
    rail(
        w,
        f,
        [
            (117, 0.209, 2.457, 15.393, -1.152, 2.414, 3.761, 56.951, 1.859),
            (123, 0.449, 1.862, 15.351, -0.674, 2.308, 3.704, 58.192, 3.336),
            (132, 1.151, 2.078, 15.523, 0.921, 2.311, 3.781, 56.897, -4.114),
            (143, 3.97, 2.06, 15.219, 1.561, 2.392, 4.003, 54.63, -4.617),
        ],
    )
    kick(w, f, 121, 0.152)
    w.meta["base"] = 0.813
    return w


def exception(f):
    w = setstreet(f, "But not me", 7, gates=False, cars=False)
    n = w.root
    spectators(w, f, 6, skip=(3, 4))
    if f < 166:
        peloton(w, 109)
        p = pop(f, 144, 157, 1.04)
        h = pulse(f, 154, 162, 167)
        q = actor(
            n,
            "hero",
            0,
            0.026,
            7,
            10,
            t=f / 30,
            mood="side" if f < 150 else "proud" if f < 161 else "evil",
            body=(4.31 + 15 * h, -12 + 5 * p, 4 - 7 * p + 5 * h),
            head=(11 - 16 * p - 15 * h, 5 - 9 * p, 2 - 6 * p),
            arms=[(-34 - 7 * p + 68 * h, 15, -9), (-48 - 14 * p + 87 * h, -26 - 16 * p + 22 * h, 4 + 12 * h)],
            legs=[(2 + 11 * h, 0, -2), (-3 - 18 * h, 4, 3)],
            blink=148 <= f < 150,
            speak=speak(f, 3),
        )
        rail(
            w,
            f,
            [
                (143, -1.825, 5.664, 15.548, -0.019, 3.683, 7.556, 54.01, 2.861),
                (152, 0.544, 4.948, 13.433, 0.103, 3.912, 7.684, 49.747, -1.174),
                (157, 0.724, 4.748, 12.947, 0.121, 4.029, 7.51, 47.628, -3.006),
                (166, 0.642, 3.397, 13.751, 0.179, 3.614, 7.793, 53.449, -5.02),
            ],
        )
        kick(w, f, 154, 0.094)
        w.meta["base"] = 0.735
    else:
        peloton(w, 109)
        # Two switchbacks, then a dash into the lens. Close the shutter on each accent.
        w.scene = "Three dashes"
        p = eased(f, 166, 171)
        q = eased(f, 171, 177)
        r = eased(f, 177, 181.5)
        x = -1.92 + 4.17 * p - 4.555 * q + 2.333 * r
        z = 5.34 + 0.249 * (f - 166) + 3.53 * eased(f, 177, 187)
        yaw = 61 - 126 * sm(f, 169.32, 171.92) + 102 * sm(f, 175.45, 178.32) - 40 * sm(f, 179.1, 181.86)
        dist = (f - 166) * 0.978 + 2.9 * sm(f, 177, 186)
        tilt = 8 - 16 * sm(f, 169, 172) + 13.4 * sm(f, 175.9, 179.3)
        runner(
            n,
            "hero",
            f,
            x,
            0.037 + 0.716 * hang(f, 176, 7),
            z,
            yaw,
            distance=dist,
            lean=26 - 10 * sm(f, 179, 187),
            look=-yaw * 0.45,
            roll=tilt,
            mood="grin" if f >= 177.5 else "proud",
            pose=0.15,
        )
        gust(n, x, 0, z, f, direction=yaw, travel=0.91, amt=0.95)
        for k, m in enumerate([167, 172, 178]):
            if 0 <= f - m < 14:
                chips(
                    n,
                    ((-1.4, 2.4, -2.36)[k], 0.12, (5.34, 6.678, 8.084)[k]),
                    f - m,
                    r=0.74,
                    seed=k + 3,
                    count=19,
                )
        rail(
            w,
            f,
            [
                (166, -0.665, 4.544, 18.647, -1.02, 2.946, 5.721, 54.49, 3.88),
                (170, 1.126, 4.413, 17.812, 1.446, 3.324, 6.893, 55.51, -3.63),
                (174, -0.565, 3.248, 17.523, -0.227, 3.114, 8.412, 58.648, 4.925),
                (177, -1.376, 3.207, 17.739, -1.856, 3.149, 9.102, 59.548, 2.935),
                (180, 0.737, 3.291, 18.566, 0.139, 3.595, 10.745, 59.61, -4.631),
                (184, 0.205, 4.036, 18.566, 0.113, 4.086, 11.967, 55.309, 1.254),
                (187, 0.234, 4.424, 18.973, 0.148, 4.331, 14.31, 55.781, 0.456),
            ],
        )
        w.meta["shutter"] = 0.126
        for t in (168, 174, 180):
            kick(w, f, t, 0.123, 6)
        w.meta["base"] = 0.751
    return w


def frame(f):
    if f < 53:
        return record(f)
    if f < 143:
        return overtake(f)
    return exception(f)
