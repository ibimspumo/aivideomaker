"""Blue hour in the lantern district. Source time is in 30 Hz ticks."""

from functools import lru_cache
from math import cos, sin, pi, sqrt
from random import Random

import numpy as np

from engine.particles import Emitter
from cast import actor, cat
from plaza import streetlamp, car
from stage import G, World, grid, ring, pulse, sm

INK = "182039"
BRASS = "e49c49"


@lru_cache(None)
def umbrella():
    """A ribbed canopy with a scalloped edge, modelled in the grip's frame."""
    w = World()
    n = w.root
    n.cyl(0, 1.65, 0, 0.068, 4.65, "bab9ae", "metal")
    n.cyl(0, -0.26, 0, 0.14, 0.91, "46253a", "oak")
    n.cyl(0, -0.69, 0, 0.16, 0.08, BRASS, "brass")
    n.cyl(0, 4.31, 0, 0.095, 0.46, BRASS, "brass")
    n.ball(0, 4.52, 0, 0.17, 0.18, 0.17, "fedc91", "brass")

    def point(r, s):
        angle = pi * (s - 0.5) / 5
        a = sin(s * pi)
        length = (3.04 - 0.15 * a) * r
        return (sin(angle) * length, 4.28 - 1.13 * r * r + 0.1 * r * a, cos(angle) * length)

    patch = []
    for i in range(10):
        row = []
        for j in range(6):
            x, y, z = point(0.003 + 0.997 * i / 9, j / 5)
            row.append([x, y, z, 0.22 * x, 1.0, 0.22 * z, j / 5, i / 9])
        patch.append(row)
    grid("silk_panel", patch)
    for k in range(10):
        q = n.at(ry=36 * k)
        q.mesh("silk_panel", ("fa3847", "cc183b")[k % 2], "silk")
        for j in range(5):
            q.line(point(1, j / 5), point(1, (j + 1) / 5), 0.037, "ffac76", "lit")
        for j in range(9):
            q.line(point(j / 9, 0), point((j + 1) / 9, 0), 0.039, INK, "metal")
        q.line((0, 3.04, 0), point(0.58, 0), 0.025, BRASS, "brass")
        q.ball(*point(1, 0), 0.09, 0.1, 0.09, BRASS, "brass", detail="pearl")
    return w.finish()


def lantern(n, color):
    n.ball(0, 0, 0, 0.81, 0.98, 0.81, color, "glow", detail="pearl")
    for s in (-1, 1):
        n.cyl(0, s * 0.457, 0, 0.41, 0.109, INK, "metal", k="stick")
        n.cyl(0, s * 0.365, 0, 0.56, 0.035, BRASS, "brass", k="stick")
    n.cyl(0, -0.669, 0, 0.079, 0.35, "ee5b34", "cloth", k="stick")


def building(n, number):
    cyan = number % 2
    warm = ("ff9943", "ffca7e", "fa7e49")
    cool = ("36bad1", "91e7ff", "53d8ed")
    colors = cool if cyan else warm
    fascia = "087c8f" if cyan else "c7323a"
    n.box(0, 9, -3, 14, 18, 6, "424063" if cyan else "724857", "brick", r=0)
    for x in range(-6, 7, 3):
        n.box(x, 3, 0.04, 2.77, 4.7, 0.18, colors[abs(x // 3) % 3], "lit")
        for sign in (-1, 1):
            n.box(x + sign * 1.418, 3, 0.165, 0.186, 6, 0.22, INK, "oak")
        n.box(x, 4.4, 0.15, 3, 0.145, 0.2, INK, "wood")
        n.box(x, 2, 0.15, 3, 0.092, 0.2, INK, "wood")
        n.box(x, 2.84, 0.15, 0.096, 3.18, 0.2, "462a32", "wood")
        for y in (10, 15):
            n.box(x, y, 0.06, 2.25, 3.26, 0.21, INK, "metal")
            n.box(x, y, 0.20, 1.98, 2.96, 0.14, colors[1] if (x + y + number) % 3 == 0 else "254967", "lit")
            n.box(x, y + 0.51, 0.29, 2.1, 0.135, 0.11, INK, "metal")
            n.box(x, y, 0.29, 0.097, 3, 0.12, INK, "metal")
    for y in (0.63, 5.45, 7.88, 12.58, 17.92):
        n.box(0, y, 0.19, 14, 0.32, 0.6, INK, "metal")
    n.box(0, 6.87, 0.52, 13.89, 1.49, 1.03, fascia, "plastic")
    n.box(0, 7.65, 1.1, 13.87, 0.11, 0.15, colors[1], "glow")
    for x in range(-6, 7, 2):
        n.box(x, 5.82, 0.8, 1.997, 0.15, 1.96, fascia if x % 4 else "f5ca9d", "cloth", rx=15)
        n.box(x, 5.35, 1.68, 1.996, 0.53, 0.18, fascia if x % 4 else "f5ca9d", "cloth")
    for x in (-5.3, -1.7, 1.7, 5.3):
        lantern(n.at(x, 4.76, 1.96), colors[1])
    q = n.at(-4.84, 8.4, 2.1, ry=90)
    q.box(0, 0, 0, 2.52, 6, 0.49, INK, "metal")
    for x in (-1.12, 1.12):
        q.box(x, 0, 0, 0.111, 5.61, 0.62, colors[0], "glow")
    for h in (-1.7, 0, 1.7):
        q.box(0, h, 0, 0.875, 0.875, 0.61, colors[1], "glow", rz=45)


WATER_Y = 0.005


@lru_cache(None)
def puddles():
    # Each pool is a flat triangle fan. Its rim also defines the exact splash region.
    pools = []
    for i, (x, z, rx, rz) in enumerate(
        (
            (-0.64, 6.52, 1.66, 1.13),
            (1.34, 6.23, 0.25, 0.23),
            (1.61, 6.56, 0.14, 0.12),
            (0.76, 4.27, 1.28, 0.7),
            (-0.61, 4.64, 0.23, 0.17),
            (-0.98, 4.18, 0.15, 0.19),
            (-2.41, 2.1, 1.30, 1.62),
            (-1.97, -0.38, 0.26, 0.18),
            (2.79, 1.4, 0.74, 1.28),
            (1.19, -1.62, 1.74, 1.14),
            (-3.31, -3.12, 1.36, 1.71),
            (0.73, -6.76, 2.34, 1.10),
            (-2.62, -9.6, 1.84, 1.02),
            (3.3, -13.3, 1.42, 1.56),
        )
    ):
        rim = []
        for j in range(60):
            a = 2 * pi * j / 60
            k = (
                1
                + 0.14 * sin(3 * a + i)
                + 0.09 * cos(5 * a - i)
                + 0.06 * sin(9 * a + 2 * i)
                + 0.032 * sin(14 * a + i)
            )
            rim.append((x + rx * k * sin(a), z + rz * k * cos(a)))
        edges = list(zip(rim, rim[1:] + rim[:1]))
        name = f"rain_pool_{i}"
        G[name] = np.asarray(
            [(u, WATER_Y, v, 0, 1, 0, u, v) for a, b in edges for u, v in ((x, z), a, b)], np.float32
        )
        pools.append((name, x, z, 1.34 * rx, 1.34 * rz, edges))
    return pools


def water(x, z):
    for _, cx, cz, rx, rz, edges in puddles():
        if abs(x - cx) > rx or abs(z - cz) > rz:
            continue
        inside = False
        closest = 100.0
        for (u, v), (s, t) in edges:
            dx, dz = s - u, t - v
            if (v > z) != (t > z) and x < u + (z - v) * dx / dz:
                inside = not inside
            f = max(0, min(1, ((x - u) * dx + (z - v) * dz) / (dx * dx + dz * dz)))
            closest = min(closest, (x - u - f * dx) ** 2 + (z - v - f * dz) ** 2)
        if inside:
            return sqrt(closest)
    return 0.0


@lru_cache(None)
def alley():
    w = World()
    n = w.root
    n.box(0, -0.36, -28, 95, 0.72, 144, "42475a", "asphalt", r=0)
    for name, *_ in puddles():
        n.mesh(name, "324362", "puddle")
    for side in (-1, 1):
        n.box(side * 7, 0.136, -22, 4, 0.27, 72, "525678", "stone")
        for j in range(4):
            building(n.at(side * 8.46, 0.27, 1 - j * 14, ry=-90 * side), j + (side > 0))
        for z in range(-31, 0, 12):
            streetlamp(n.at(side * 5.45, 0.27, z, s=0.78))
        streetlamp(
            n.at(side * 5.45, 0.27, 3.8, s=0.78),
            "ffac62" if side < 0 else "61cfff",
            2.5 if side < 0 else 1.72,
            14,
        )
    car(n.at(-2.44, 0, -13, ry=9), "67729b")
    car(n.at(2.57, 0, -24, ry=-8), "df6053")
    # A sagging string of bulbs above the near end of the street.
    prev = None
    for i in range(-10, 11):
        x = i * 0.82
        point = (x, 10.28 + 0.041 * x * x, -0.42 - 0.37 * x)
        if prev:
            n.line(prev, point, 0.035, INK, "metal")
        prev = point
        q = n.at(*point)
        q.cyl(0, -0.071, 0, 0.088, 0.15, BRASS, "brass", k="stick")
        q.ball(0, -0.222, 0, 0.188, 0.23, 0.188, "ffe8a6" if i % 2 else "ffac57", "glow", detail="pearl")
    for row, z in enumerate((-5.7, -13.6, -25)):
        prev = None
        for i in range(-8, 9):
            x = i * 1.03
            point = (x, 9.24 + 0.022 * x * x + row * 1.3, z + x * 0.09)
            if prev:
                n.line(prev, point, 0.054, INK, "metal")
            prev = point
            if i % 2:
                lantern(n.at(*point).at(0, -0.53, 0), ("ff7838", "ffbb5c")[(i // 2) % 2])
            else:
                n.ball(x, point[1] - 0.12, point[2], 0.113, 0.184, 0.113, "fff0a1", "glow", detail="pearl")
    rng = Random(27)
    for i in range(-4, 5):
        h = rng.uniform(14, 32)
        q = n.at(i * 7, 0, -53 - rng.random() * 7)
        q.box(0, h / 2, 0, 7, h, 7, "242841", "wall", r=0)
        for y in range(2, int(h), 2):
            for x in (-2, 0, 2):
                if rng.random() < 0.54:
                    q.box(x, y, 3.54, 0.97, 1.12, 0.1, rng.choice(("ffb873", "6dd4ff", "b8d7fc")), "lit", r=0)
    n.light(-2.96, 5.1, -2.5, "ff7b32", 8.6, 2.06)
    n.light(3.77, 4.93, -2.53, "54d6ff", 9.6, 2.11)
    n.light(0.57, 3.64, 5.64, "ffdeb3", 9.11, 0.27)
    n.light(1.86, 1.25, 4.65, "92bcff", 6.7, 0.38)
    for side in (-1, 1):
        n.light(side * 5.5, 4, -8, "ffaf62" if side < 0 else "4ad7ff", 11, 2.6)
    ring("puddle_ring", r=0.025, n=16, m=4)
    return w.finish()


SHOWERS = Emitter("rain", (-0.36, 12, -1), (6, 0.4, 9), rate=356, seed=873, wind=(1.34, 0.14), ground=WATER_Y)
DUST = Emitter("dust", (0, 3, -2), (5, 2.9, 5), rate=24, seed=51, wind=(0.64, 0.18))
LEAVES = Emitter("leaf", (-3, 10, -3), (5, 0.21, 6), rate=7, seed=509, wind=(1.28, 0.25))
SPARKS = Emitter("spark", (3.14, 0.47, -2.16), (0.025, 0.025, 0.025), rate=109, seed=11, wind=(-0.7, 0.3))


def covered(x, z):
    return (x - 0.7) ** 2 + (z - 1.3) ** 2 < 2.83**2


def draw_particles(n, t, emitter):
    for p in emitter.sample(t, water, covered):
        if p.kind == "rain" and p.tail != p.position:
            n.line(p.position, p.tail, p.size, "b6c4df", "lit", k="box")
        elif p.kind == "ring":
            n.at(*p.position, rx=90, s=p.size).mesh("puddle_ring", "8d9db3", "metal")
        elif p.kind == "splash":
            n.ball(*p.position, p.size, p.size, p.size, "bdd8f2", "lit", detail="pearl")
        elif p.kind == "spark" and p.tail != p.position:
            n.line(p.position, p.tail, p.size, "ff9b27", "glow", k="box")
        elif p.kind == "dust":
            n.ball(*p.position, p.size, p.size, p.size, "ffeaa7", "lit", detail="pearl")
        elif p.kind == "leaf":
            q = n.at(*p.position, *p.rotation)
            q.ball(0, 0, 0, p.size * 0.73, p.size * 0.11, p.size * 1.6, "e88328", "leaf", detail="pearl")
            q.box(
                0,
                p.size * 0.05,
                -p.size * 0.22,
                p.size * 0.055,
                p.size * 0.053,
                p.size * 1.5,
                "973622",
                "wood",
                r=0,
            )


def rain(f, emitter=SHOWERS):
    t = f / 30
    w = World()
    n = w.root
    w.scene = "Blue hour"
    w.meta["focus"] = 13.35
    w.hue = "night"
    w.sun = (-0.66, 0.48, -0.62)
    w.shadow = (0, 2.1, 1.1, 26)
    w.extend(alley())
    if emitter:
        draw_particles(n, t, emitter)
    look = pulse(f, 24, 51, 116)
    shelter = sm(f, 48, 86) - sm(f, 131, 170)
    grin = pulse(f, 90, 104, 121)
    rig = actor(
        n,
        "hero",
        -0.96,
        0.016,
        0,
        4,
        t=t,
        head=(6 + 21 * look, -10 + 35 * look + 0.082 * f, -4 - 8 * look + grin * 4),
        mood="grin" if 97 <= f < 134 else "smile",
        arms=[(-7 + 3 * sin(3 * t), 0, -7), (-62 - 7 * shelter, -11 + 7 * shelter, 2)],
        legs=[(0, -7, 0), (0, 8, 0)],
        blink=39 <= f < 42 or 126 <= f < 129,
    )
    grip = rig["hand"][1].pos()
    n.at(*grip, rx=-5 + sin(2 * t), rz=1.5 - 14 * shelter + 1.35 * sin(t), ry=5 * t).paste(umbrella())
    glance = pulse(f, 35, 69, 117)
    cat(
        n.at(1.38, 0.01, 1.98, ry=-13, s=0.81),
        t,
        mood="wink" if 116 <= f < 131 else "happy",
        head=(-5 - 25 * glance, -42 * glance + 3, 4 - 11 * glance + grin * 6),
        blink=72 <= f < 75,
        paw=79 * pulse(f, 88, 103, 127),
    )
    u = sm(f, 0, 180)
    w.camera(
        (-1.63 + 3.07 * u, 1.83 + 0.81 * u, 14.61 - 0.69 * sin(t * 0.71)), (0.07, 3.17 + 0.24 * u, 0.3), 48.5
    )
    return w


SCENES = {
    "rain": rain,
    "clear": lambda f: rain(f, None),
    "dust": lambda f: rain(f, DUST),
    "leaves": lambda f: rain(f, LEAVES),
    "sparks": lambda f: rain(f, SPARKS),
}
