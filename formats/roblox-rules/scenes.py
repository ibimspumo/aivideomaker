"""A chase in Signal Square. The signal freezes both runners, including their limbs."""

from math import sin, cos

from art import label
from cast import actor
from stage import World, sm


def square(red, travel=0, board=False):
    w = World()
    w.hue = "late"
    w.sun = (-0.6, 0.8, 0.33)
    w.meta["base"] = 0.73
    n = w.root.at(0, 0, -travel)
    n.box(0, -0.28, 0, 60, 0.5, 65, "67506d", "road")
    for x in range(-4, 5):
        for z in range(-9, 6):
            n.box(x * 2, -0.12, z * 2, 1.98, 0.24, 1.98, "c09682" if (x + z) % 2 else "c59b86", "stone")
    for s in (-1, 1):
        for i, col in enumerate(("4c98a9", "d27356", "ce9244", "62837b", "ab5b6d", "4680ae")):
            p = n.at(8.6 * s, 0, 5 - 5 * i, ry=-90 * s)
            height = 9 + 2 * sin(4 * i + s)
            p.box(0, height / 2, 0, 5, height, 6, col, "wall")
            p.box(0, height, 0, 5.25, 0.4, 6.6, "e9be87", "stone")
            for j in (2, 5, 8):
                for x in (-1.25, 1.25):
                    p.box(x, j, 3.04, 1.1, 1.6, 0.1, "332c49", "metal")
                    p.box(
                        x,
                        j,
                        3.12,
                        0.84,
                        1.37,
                        0.1,
                        "ffc771" if (i + j) % 3 else "20263c",
                        "lit" if (i + j) % 3 else "glass",
                    )
    for z in range(-15, 8, 4):
        n.box(0, 0, z, 0.28, 0.015, 2, "ffebc5", "road")
    signal = n.at(-3.85 if board else -2.13, 0, 0)
    signal.cyl(0, 2.4, 0, 0.22, 4.8, "35404a", "steel")
    signal.box(0, 5.39, 0, 1.27, 2.66, 0.77, "272441", "metal", r=0.16)
    for y, c, on in ((6.01, "ff271f", red), (4.78, "1aff75", not red)):
        signal.cyl(0, y, 0.41, 1.05, 0.1, "181726", "rubber", rx=90)
        signal.cyl(0, y, 0.49, 0.85, 0.14, c if on else "321f34", "glow" if on else "metal", rx=90)
        if on:
            signal.light(0, y, 0.78, c, 7, 3)
    return w


def keeper(n, t):
    # A hovering signal bell with an articulated tripod.
    p = n.at(0, 6.7 + 0.18 * sin(t * 0.18), 0, rz=5 * cos(t * 0.2))
    p.ball(0, 0, 0, 3.9, 3.9, 3.7, "251938", "metal")
    p.cyl(0, -1.2, 0, 4.25, 0.38, "ffb550", "brass")
    p.hoop(0, 0.1, 1.62, 1.01, "ffb749", "brass")
    p.ball(0, 0.1, 1.66, 1.94, 1.95, 0.96, "ff6026", "glow")
    p.ball(0.13 * sin(t * 0.23), 0.1, 2.1, 0.46, 1.45, 0.33, "110f1b", "metal")
    p.light(0, 0.15, 2.63, "ff3914", 5, 0.7)
    for i in range(3):
        side = i - 1
        knee = (side * 3.2, 3.9, 0.8 + 1.4 * sin(t * 0.28 + i * 2))
        foot = (side * 2.7, max(0, sin(t * 0.28 + i * 2)), 1.6 * cos(t * 0.28 + i * 2))
        for a, b in (((side, 5.9, 0), knee), (knee, foot)):
            n.line(a, b, 0.45, "241f32", "metal")
        n.ball(*knee, 0.7, 0.7, 0.7, "ffd082", "brass")


def law(f):
    w = square(True, board=True)
    p = w.root.at(0.03, 4.32, 0, ry=5)
    p.box(0, 0, 0, 4.3, 3.75, 0.25, "361e35", "wood", r=0.12)
    p.box(0, 0, 0.14, 4.07, 3.51, 0.08, "fee5b0", "plastic")
    p.cyl(0, -2.62, -0.25, 0.37, 3.36, "693c3c", "wood")
    for i, (text, c) in enumerate((("BEI ROT", "a61820"), ("STEHEN ALLE", "291726"), ("AUCH ER.", "a61820"))):
        p.tile(0, 1 - i, 0.194, 3.8, 0.84, label(text, c, ar=4.5))
    w.dolly(f / 46, (-1, 4, 10.5, 0, 4.31, 0, 50), (0.5, 4.05, 9.3, 0, 4.2, 0, 49))
    return w


def chase(f, mode):
    travel = (
        (min(f, 22) - 22) * 0.115
        if mode == "pursuit"
        else min(f, 66) * 0.115
        if mode == "countdown"
        else 7.59
    )
    w = square(mode == "pursuit" and f >= 22, travel)
    n = w.root
    if mode == "pursuit":
        t = min(f, 22)
        z = -8 + 0.09 * t
        w.dolly(f / 44, (-1.5, 3.3, 13, -0.4, 4.14, 0, 51), (-0.3, 3.5, 11, -0.3, 4.13, 0, 49))
    elif mode == "countdown":
        t = 22 + f
        z = -6.02 + f * 0.043
        w.dolly(f / 66, (0, 3.5, 11, 0, 4.25, 0, 49), (1.2, 2.6, 9.8, 0, 4.25, 0, 51))
    else:
        t = 88 + min(26, f) if mode == "flare" else 114
        z = -3.18 + (t - 88) * 0.035
        w.dolly(
            f / (54 if mode == "flare" else 60),
            (1.2, 4.8, 9.3, 0.8, 4.25, 0, 48),
            (0, 4, 8.4, 0.78, 4.8, 0, 47),
        )
        if mode == "choice":
            w.dolly(f / 60, (0, 3.2, 9.7, 0.62, 4.5, 0, 49), (-0.5, 3.2, 8.3, 0.72, 4.85, 0, 51))
    keeper(n.at(1.36, 0, z), t)
    held = mode in ("flare", "choice")
    up = sm(f, 0, 21) if mode == "flare" else float(held)
    hero = actor(
        n,
        3,
        0,
        0,
        0,
        t=t / 30,
        walking=0 if held else 1,
        phase=t * 0.31,
        head=(0, -24 + 45 * up, 0),
        mood="sweat" if mode != "flare" or f >= 26 else "think",
        arms=[(-3, 0, -6), (-16 - 78 * up, 0, 0)] if held else None,
    )
    if held:
        on = mode == "choice" or f >= 26
        lamp = n.at(*hero["hand"][1].pos()).at(0, 0.41, 0.37)
        lamp.box(0, 0, 0, 0.98, 0.73, 0.48, "241933", "metal", r=0.12)
        lamp.box(
            0, 0, 0.29, 0.8, 0.52, 0.14, "ff1211" if on else "88161c", "glow" if on else "plastic", r=0.06
        )
        if on:
            lamp.light(-0.42, 0.15, 0.1, "ff0e09", 6, 4.4 if mode == "flare" or f % 17 > 3 else 0.3)
    return w


SCENES = {
    "law": law,
    **{mode: lambda f, m=mode: chase(f, m) for mode in ("pursuit", "countdown", "flare", "choice")},
}
