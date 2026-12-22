"""A strength benchmark, weak relic, absorption and a matching giant. Times in ticks."""

from math import cos, sin, tau

from art import label
from cast import actor
from stage import World, mix, sm


def ruins(night):
    w = World()
    n = w.root
    w.hue = "night" if night else "dawn"
    w.sun = (-0.55, 0.75, 0.39)
    w.meta["base"] = 0.74
    n.box(0, -0.3, 0, 60, 0.54, 60, "364159", "stone")
    for x in range(-4, 5):
        for z in range(-5, 5):
            n.box(x * 2.7, -0.12, z * 2.7, 2.67, 0.24, 2.67, "736489" if (x + z) % 2 else "837394", "stone")
    for side in (-1, 1):
        for z in range(-16, 4, 4):
            p = n.at(side * 5.7, 0, z)
            p.cyl(0, 5, 0, 1.4, 10, "9086aa", "stone")
            for h in (0.53, 7.7, 8.2, 9.7):
                p.cyl(0, h, 0, 1.75, 0.28, "ffbd5b", "brass")
            p.box(-side * 1.52, 6.12, 0, 1.7, 3.8, 0.11, "8f2847", "cloth")
            p.box(-side * 1.52, 5.9, 0.08, 0.88, 0.88, 0.05, "ffce73", "metal", rz=45)
            p.box(-side, 8, 0, 3.22, 0.14, 0.15, "ffc06b", "brass")
        for i in range(10):
            n.ball(
                side * (2 + i), 2, -18 + 3 * sin(i), 6, 10 + 6 * cos(i), 7, "44315a", "stone", detail="clump"
            )
        for i in range(4):
            p = n.at(side * (2.5 + i * 0.55), 0, -5 - i)
            p.cyl(0, 1, 0, 0.3, 2, "553951", "wood")
            p.ball(0, 1.9, 0, 0.4, 0.8, 0.4, "ff9645", "glow", detail="rock")
    return w


def jewel(n, size, color, on=True):
    p = n.at(s=size)
    p.ball(0, 0, 0, 0.84, 1.36, 0.84, color, "plastic_gloss" if on else "metal", detail="clump")
    if on:
        p.box(0, 0, 0.42, 0.28, 0.28, 0.07, "fff8eb", "glow", rz=45)
        p.box(0, 0, -0.42, 0.28, 0.28, 0.07, "fff8eb", "glow", rz=45)
    p.hoop(0, 0, 0, 0.51, "ffe692", "brass", rx=22)
    for side in (-1, 1):
        p.box(0, side * 0.66, 0, 0.19, 0.19, 0.19, "ffcf5d", "brass", rz=45)


def exhibit(f, guard=False, absorb=False, reveal=False):
    w = ruins(absorb or reveal)
    n = w.root
    color = "ff9933" if guard else "33efff"
    if guard:
        power, size = 99, 1.02
    elif reveal:
        power, size = 64, 1.39
    elif absorb:
        contacts = (20, 40, 60)
        power = (0, 1, 8, 64)[sum(f >= t for t in contacts)]
        size = 0.52 + 0.29 * sum(sm(f, t, t + 6) for t in contacts)
    else:
        power, size = 0, 0.52
    mood = "smug" if guard else "gasp" if reveal or power else "sad"
    hero = actor(
        n,
        7 if guard else 2,
        x=-0.68,
        yaw=7,
        t=f / 30,
        mood=mood,
        head=(-14 if reveal else 6, 22 - 25 * sm(f, 24, 42), 0),
        arms=[(-4, 0, -8), (-84 - 8 * sm(f, 0, 23), 0, 0)],
    )
    origin = hero["hand"][1].pos()
    gem = n.at(*origin).at(0, 0.51 + size * 0.7 + 0.05 * sin(f * 0.18), 0)
    jewel(gem.at(ry=3 * f), size, color if power else "695589", power > 0)
    if power:
        gem.light(0, 0.1, 0.45, color, 6, 2.1)
    if not reveal:
        badge = n.at(0, 7.08, 0.42, ry=5)
        badge.box(0, 0, 0, 3.24, 0.96, 0.14, "f7cf71", "brass", r=0.07)
        badge.tile(
            0,
            0,
            0.081,
            3.04,
            0.79,
            label("LVL  " + str(power), "fff5b4" if guard else "8efbff", "1d1834", ar=3.8),
            "panel",
        )
    if absorb:
        for i in range(21):
            t = sm(f, 20 * (i // 7) + i % 7, 20 * (i // 7 + 1))
            a = i * tau / 7 + t * 1.7
            r = 4 * (1 - t)
            if r > 0 and t > 0:
                gem.ball(r * cos(a), r * sin(a), 0, 0.17, 0.24, 0.17, "7bffff", "glow", detail="rock")
        w.dolly(f / 84, (1.7, 5.1, 9.3, 0.42, 5.08, 0.2, 44), (-1.5, 4.1, 10.3, 0.15, 4.68, 0, 43))
    elif not reveal:
        w.dolly(f / 46, (1.7, 2.9, 11.3, 0, 3.83, 0, 43), (-0.2, 3.35, 9.35, 0, 4.26, 0, 43))
    else:
        w.meta["focus"] = 10.3
        giant = n.at(0, -3 + 3 * sm(f, 0, 32), -7)
        giant.box(0, 5, 0, 8, 8, 3, "342947", "stone", r=0.8)
        giant.box(0, 10.4, 0, 6.6, 4.5, 4, "5a4f6c", "stone", r=0.6)
        for side in (-1, 1):
            giant.box(side * 5, 5, 0, 2.8, 7.2, 3.7, "51425d", "stone", rz=side * 10, r=0.7)
            giant.box(
                side * 1.42,
                10.7,
                2.04,
                2,
                0.18 + 0.6 * sm(f, 14, 18),
                0.23,
                "ff7520" if f >= 14 else "14121c",
                "glow" if f >= 14 else "metal",
                rz=side * 17,
            )
            giant.box(side * 2.38, 12.7, 0, 0.95, 3.36, 1, "f1b650", "brass", rz=-side * 21)
        jewel(giant.at(0, 6.7, 1.8), 2.1, color)
        giant.light(0, 7.15, 3, color, 8, 1.8)
        if f >= 14:
            giant.light(0, 10.4, 3.3, "ff5920", 8, 3.5)
        w.dolly(f / 64, (1, 1.9, 11, 0, 5.2, -2.5, 54), (0.6, 2.3, 7, 0, 6.3, -4, 52))
    return w


SCENES = {
    "benchmark": lambda f: exhibit(f, guard=True),
    "zero": exhibit,
    "absorb": lambda f: exhibit(f, absorb=True),
    "awakening": lambda f: exhibit(f, reveal=True),
}
