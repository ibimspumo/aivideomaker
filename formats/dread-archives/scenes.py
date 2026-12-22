"""Lake district set, a print in the field journal, and a legend in two inks."""

from math import pi, sin
from random import Random

from figures import GOLD, INK, ferryman, keeper

from engine.story2d import gradient


def sky(g, t, paper=False):
    rng = Random(53)
    g.box(
        gradient(
            -30,
            458,
            *(
                ("a45535", "f5b963", "ffe4a8")
                if paper
                else ("0c1230", "232656", "625283", "ff9273")
            ),
        ),
        -600,
        -600,
        1740,
        1400,
    )
    with g.layer(0.18):
        for _ in range(90):
            g.oval(
                "a0fff0c8",
                rng.randrange(-50, 600),
                rng.randrange(380),
                rng.uniform(0.4, 1.6),
            )
        g.glow(365, 225, 182, "affff2ae", "43ffbf6a", "00ffaa46")
        g.oval("ffebad", 365, 225, 69)
        for _ in range(14):
            x = rng.randint(-200, 500) + 3 * t
            y = rng.randint(114, 345)
            g.path(
                "44fdb694",
                (x - 100, y),
                (x, y - 6),
                (x + 50, y - 14, x + 89, y - 3),
                (x + 221, y + 2),
            )
    for k in range(3):
        with g.layer(0.32 + k * 0.16):
            ridge = (
                ["915037", "63392d", "3e2424"]
                if paper
                else ["574567", "30305a", "17203d"]
            )
            y = 310 + 57 * k
            points = [(-400, 600)]
            for x in range(-400, 960, 12):
                h = y - 53 * sin(x * 0.016 + k * 4) - rng.random() * 12
                points.append((x, h))
                if k:
                    points.extend([(x + 5, h - rng.randint(9, 43)), (x + 10, h)])
            g.path(ridge[k], *points, (960, 600))
            for _ in range(7):
                x = rng.randrange(-80, 580)
                g.oval(
                    "27fdb8a2", x, y + 21 + rng.randrange(24), rng.randrange(75, 260), 3
                )


def house(g, x, y, s, tower=False):
    with g.at(x, y, s):
        g.box("291f28", -31, -90, 62, 90)
        g.box("6b3530", -31, -90, 12, 90)
        if tower:
            g.box("291f28", -31, -163, 62, 79)
            g.box("e6ad64", -16, -145, 32, 49, 15)
            g.path(
                "291f28",
                (-12, -112),
                (-7, -119, -10, -134, 0, -134),
                (10, -134, 7, -119, 12, -112),
            )
            g.box("291f28", -2, -250, 4, 50)
            g.box("291f28", -12, -240, 24, 4)
        top = -157 if tower else -88
        g.path("331e25", (-45, top), (0, top - (65 if tower else 37)), (45, top))
        g.path("ad4932", (-42, top), (0, top - (65 if tower else 37)), (-14, top))
        for dx in (-15, 13):
            g.glow(dx, -54, 36, "baff841b", "00ff7b13")
            g.box("ffdb75", dx - 6, -65, 12, 22, 2)
            g.box("3e2723", dx - 6, -56, 12, 2)


def waves(g, t, y, paper=False):
    rng = Random(21)
    g.box(
        gradient(
            y,
            y + 421,
            *(
                ("ae613e", "5c302d", "281a22")
                if paper
                else ("605782", "1d3453", "0a1326", "060b1e")
            ),
        ),
        -500,
        y,
        1550,
        1000,
    )
    for i in range(165):
        dx = rng.uniform(-1, 1)
        h = rng.random() ** 1.8 * 494
        shine = i % 3 == 0
        x = (365 + dx * (29 + h * 0.28) if shine else 270 + dx * 485) + 10 * sin(i + t)
        g.oval(
            "87ffcc79" if shine else "62203049",
            x,
            y + h,
            rng.uniform(3, 36),
            rng.uniform(0.4, 2),
        )


def pier(g):
    for x in (-30, 98, 253):
        g.box(INK, x, 501, 23, 260, 5)
        g.box("61414a", x, 503, 7, 102)
        g.oval("b57852", x + 11, 502, 11, 4)
        for i in range(4):
            g.path("996348", (x - 2, 510 + i * 5), (x + 24, 514 + i * 5), stroke=4)
    g.box(INK, -350, 527, 647, 29)
    for x in range(-350, 280, 43):
        g.path("88564c", (x, 527), (x + 37, 527), (x + 46, 537), (x, 537))
        g.box("302031", x, 538, 41, 12)
        g.box("ce8852", x, 536, 42, 2)
        g.oval(INK, x + 12, 531, 2, 1.5)


def lake(g, shot, t, u):
    sky(g, t)
    with g.layer(0.72):
        waves(g, t, 448)
    with g.layer(1):
        if "boat" in shot:
            start, end, s, y = shot["boat"]
            x = start + (end - start) * u
            g.glow(x, y - 168 * s, 203 * s, "9168f4eb", "0029ccf4")
            with g.at(x, y, s):
                ferryman(g, t)
                for j in range(7):
                    g.oval(
                        "846ce9ce", j * 42 - 103, 3 + 6 * j, 54 + 23 * sin(t * 4 + j), 1
                    )
        if "walk" in shot:
            a, b = shot["walk"]
            x = a + (b - a) * u
            stride = sin((x - a) * pi / 38) if a != b else 0
            lit = t < shot.get("out", 1000)
            look = shot.get("look", 0)
            with g.at(x, 556, 1, flip=True):
                keeper(g, t, shot.get("reflection", lit), stride, look)
            g.box(gradient(550, 830, "4a122448", "8910294d"), -300, 555, 1200, 420)
            for i in range(26):
                g.oval(
                    "83203657",
                    x + 98 * sin(i * 3 + t),
                    565 + i * 10,
                    66 + 23 * sin(t + i),
                    1.4,
                )
            pier(g)
            with g.at(x, 531):
                keeper(g, t, lit, stride, look, -0.39 < t - shot.get("out", 1000) < 0.1)
            if lit:
                g.glow(x + 74, 518, 60, "5dff9921", "00ff6523")
    with g.layer(1.13):
        rng = Random(23)
        for i in range(57):
            x = rng.choice([-30, 552]) + rng.uniform(-65, 67)
            h = rng.randrange(540, 913)
            g.path(
                "080e1f",
                (x - 17, 970),
                (x + 28, h + 21, x + sin(t + i) * 12, h),
                (x, 968),
            )
        for i in range(32):
            x = rng.randint(-90, 680)
            y = (rng.randrange(960) - 12 * t) % 960
            g.oval("a2ffdc84", x + 14 * sin(i + t), y, 1.6)


def legend(g, shot, t, u):
    sky(g, t, True)
    with g.layer(0.86):
        for x, s in [
            (-14, 0.94),
            (77, 1.3),
            (157, 1),
            (251, 1.4),
            (356, 1),
            (446, 1.24),
            (539, 1),
        ]:
            house(g, x, 588, s, x == 251)
        y = 560 - 159 * u if shot.get("flood") else 401
        waves(g, t, y, True)
        x = 660 - u * 820 if shot.get("flood") else 441 - u * 314
        with g.at(x, 631, 0.77 if shot.get("flood") else 1.07):
            ferryman(g, t, False)
        for i in range(22):
            g.oval("8fea9543", x + 184 * sin(2 * i + t), 641 + i * 4, 50, 1)
    for y in (134, 706):
        g.box("43262a", 0, y - 18, 540, 36)
        for x in range(0, 551, 30):
            g.path("efb967", (x - 12, y), (x, y - 7), (x + 12, y), (x, y + 7))
    g.box("251920", 0, 0, 540, 116)
    g.box("251920", 0, 724, 540, 240)
    g.label(shot.get("heading", ""), 89, 22, "ffd192")


def dossier(g, shot, t, u):
    g.box(gradient(0, 960, "091427", "174457", "0a1121"), 0, 0, 540, 960)
    for x in (29, 37, 503, 511):
        g.box("b59764", x, 91, 1, 633)
    for y in (91, 724):
        g.box("b59764", 29, y, 482, 1)
        for x in (29, 511):
            g.path(GOLD, (x - 8, y), (x, y - 14), (x + 8, y), (x, y + 14))
    g.label(shot.get("heading", ""), 152, 20, GOLD)
    g.label(shot.get("name", ""), 219, 56, "fff6ce", face="BarlowCondensed-Bold")
    g.glow(270, 441, 220, "ab48b5ba", "00368d8f")
    for r in (168, 175, 182):
        g.oval("7da99c", 270, 440, r, stroke=1)
    g.oval("ffc672", 270, 425, 131)
    with g.at(278, 606, 1.12 + 0.05 * u):
        ferryman(g, t)
    for i in range(6):
        g.oval("5da39b", 270, 618 + i * 6, 186 - i * 20 + sin(t + i) * 12, 1.2)
    g.label(shot.get("place", ""), 688, 18, "fdd69b")


def submerged(g, shot, t, u):
    rng = Random(79)
    g.box(gradient(0, 830, "409393", "0a3851", "071028"), 0, 0, 540, 960)
    with g.layer(0.25):
        for i in range(14):
            x = rng.randrange(0, 820) + sin(i + t) * 10
            g.path(
                "1372fbd5", (x, -100), (x + 40, -100), (x - 365, 940), (x - 480, 940)
            )
        for i in range(15):
            x = (78 * t + 57 * i) % 760 - 125
            y = 486 + 87 * sin(i) + 22 * sin(3 * t + i)
            g.oval("0c2540", x, y, 15, 5)
            g.path("0c2540", (x - 9, y), (x - 22, y - 7), (x - 22, y + 7))
    with g.layer():
        g.glow(270, 365, 254, "9239f6de", "0039f6de")
        for x in (74, 399):
            g.box("091529", x, 203, 67, 656)
            g.box("285369", x + 5, 213, 9, 598)
            for j in range(14):
                g.box("1c3547", x, 255 + j * 42, 67, 2)
        g.path("081328", (31, 228), (270, 25), (509, 228))
        g.path("17364b", (31, 228), (270, 25), (143, 228))
        g.box("081328", 52, 568, 436, 360)
        g.box("234050", 52, 570, 436, 16)
        with g.at(270, 228, 1, 18 * sin(5 * t) * max(0, 1 - u)):
            g.box(INK, -10, 0, 20, 78)
            g.oval("eab465", 0, 244, 28)
            g.path(
                gradient(60, 232, "fce49e", "a3663e", "603b3a", "df8f3a"),
                (-107, 231),
                (-46, 206, -101, 62, 0, 62),
                (101, 62, 46, 206, 107, 231),
            )
            g.oval("352136", 0, 231, 107, 13)
            g.path(
                "fff0b2",
                (-74, 196),
                (-56, 139, -72, 88, -12, 71),
                (-46, 103, -39, 149, -57, 196),
            )
            for y in (201, 210):
                g.path("f3bb64", (-82, y), (0, y - 9, 82, y), stroke=3)
            g.path("ffe499", (0, 114), (-12, 140), (0, 164), (12, 140))
        for i in range(60):
            y = (rng.uniform(0, 900) - t * rng.randrange(21, 101)) % 900
            g.oval(
                "7791eedb",
                rng.randrange(10, 530) + sin(t + i) * 10,
                y,
                rng.uniform(1, 7),
                stroke=1.1,
            )


SCENES = {"lake": lake, "legend": legend, "dossier": dossier, "bell": submerged}
