"""Four-second sunrise tracking shot. The lane and the shadows stay in world space."""

from functools import lru_cache
from math import sin, cos
from random import Random

from engine.particles import Emitter
from plaza import oak
from street import runner
from stage import World


MOTES = Emitter("dust", (0, 3, -4), (5, 2.95, 29), rate=98, wind=(0.46, 0.06), seed=47)


def orchard(n, x, z, size, index):
    # Reuse the crown and branches but change the leaf palette for late summer.
    tree = oak(index % 4)
    q = n.at(x, 0, z, ry=index * 57, s=size)
    q.paste(tree)
    crown = n.world.groups["clump"][-1]
    crown[:, 12:15] *= [(1.13, 0.91, 0.67), (1.6, 1.08, 0.44), (1.0, 1, 0.75), (1.8, 0.78, 0.49)][index % 4]


def flowers(q, rng):
    for i in range(4):
        x, z = rng.uniform(-0.27, 0.27), rng.uniform(-0.41, 0.41)
        h = rng.uniform(0.31, 0.9)
        q.line((x, 0, z), (x + 0.09, h, z), 0.035, "759a27", "leaf", k="box")
        head = q.at(x + 0.09, h, z, ry=rng.uniform(-40, 40), rx=-28, rz=i * 22)
        head.cyl(0, 0, 0.03, 0.118, 0.062, "eaa225", "plastic", rx=90, k="stick")
        for j in range(5):
            head.at(rz=j * 72).box(0.106, 0, 0, 0.137, 0.109, 0.06, "fff5cc", "plain", r=0.022)


@lru_cache(None)
def countryside():
    rng = Random(620)
    w = World()
    n = w.root
    n.box(0, -0.58, -22, 215, 1.02, 215, "8ba944", "leaf", r=0)
    n.box(0, -0.168, -23, 8, 0.336, 150, "cb9867", "stone", r=0)
    for i in range(360):
        x = rng.uniform(-3.76, 3.76)
        z = rng.uniform(-34, 28)
        a = 0.03 + rng.random() ** 3 * 0.25
        n.box(
            x,
            0.004,
            z,
            a,
            0.013,
            a * 1.52,
            rng.choice(("bb8153", "d4a875", "dfa975", "a98160")),
            "stone",
            ry=rng.uniform(-90, 90),
            r=0,
        )
    for side in (-1, 1):
        for j in range(35):
            q = n.at(4.66 * side, 0.0, -53 + j * 3.1)
            q.box(0, 0.71, 0, 0.25, 1.62, 0.24, "875436", "timber", rz=side * 1.5)
            q.box(0, 1.54, 0, 0.292, 0.078, 0.297, "bb8658", "timber")
            for y in (0.49, 1.18):
                q.box(-side * 0.147, y, 1.55, 0.138, 0.187, 3.1, "ae7646", "timber")
                q.box(-side * 0.228, y, 0, 0.041, 0.067, 0.067, "58402e", "metal", r=0)
        for i in range(180):
            z = -37 + i * 0.37
            x = rng.uniform(3.12, 4.22) * side
            n.ball(
                x,
                -0.1,
                z,
                rng.uniform(0.6, 1.75),
                rng.uniform(0.24, 0.56),
                1.12,
                rng.choice(("a7b535", "98ac3b", "b3b645")),
                "leaf",
                detail="clump",
            )
            for j in range(3):
                size = rng.uniform(0.23, 0.89)
                n.box(
                    x + rng.uniform(-0.3, 0.3),
                    size * 0.43,
                    z + j * 0.102,
                    0.083,
                    size,
                    0.079,
                    rng.choice(("a0bd35", "c4c735", "a1ae22")),
                    "leaf",
                    rz=rng.uniform(-21, 21),
                    r=0,
                )
            if i % 12 == 1:
                flowers(n.at(x, 0, z), rng)
            if i % 6 == 0:
                n.ball(
                    x * 0.88,
                    0,
                    z,
                    0.51,
                    0.34,
                    0.68,
                    rng.choice(("aa876a", "ccae84")),
                    "stone",
                    detail="clump",
                )
        for i in range(11):
            n.ball(
                side * rng.uniform(14, 22),
                -2,
                -42 + i * 7,
                20,
                rng.uniform(6, 13),
                21,
                rng.choice(("97ac40", "83a237")),
                "leaf",
                detail="clump",
            )
        for j in range(6):
            orchard(
                n,
                side * rng.uniform(5.5, 6.6),
                -34 + j * 11.3 + side * 2.7,
                rng.uniform(0.92, 1.25),
                j + (side > 0),
            )
        for j in range(9):
            orchard(n, side * rng.uniform(10.5, 19), -46 + j * 8, 1.22 + rng.random() * 0.54, 3 * j)
    for j in range(-5, 6):
        n.ball(
            j * 11,
            -5,
            -73 + rng.random() * 8,
            28,
            21 + rng.random() * 19,
            27,
            "6e9070",
            "leaf",
            detail="clump",
        )
    return w.finish()


def sunlight(f):
    w = World()
    w.scene = "Sunrise run"
    w.hue = "dawn"
    w.sun = (0.086, 0.352, -0.932)
    w.shadow = (0, 2.5, -8, 73)
    w.extend(countryside())
    distance = f * 0.356
    z = -22 + distance
    t = f / 30
    x = 0.27 * sin(t * 1.86)
    yaw = 2.7 * cos(t * 1.86)
    runner(
        w.root,
        "hero",
        f,
        x,
        -0.035,
        z,
        yaw,
        distance=distance,
        pose=0.24 + 0.118 * distance,
        rate=0.79,
        lean=13,
        pitch=4,
        look=6 * sin(3 * t),
        blink=30 <= f < 33 or 95 <= f < 98,
        mood="grin" if 56 < f < 91 else "smile",
    )
    for p in MOTES.sample(t):
        px, py, pz = p.position
        if z - 13 < pz < z + 6 and (abs(px - x) > 0.95 or py < 3.6 or pz < z):
            w.root.ball(px, py, pz, p.size, p.size, p.size, "ffda78", "glow", detail="pearl")
    radius = 13.85 - 0.62 * sin(t * 1.4)
    w.camera(
        (x + 0.86 * cos(t * 1.32), 1.92 + 0.19 * cos(t * 1.86), z + radius),
        (x, 2.96 + 0.06 * sin(t * 2), z),
        42.5,
    )
    w.meta["focus"] = radius - 0.95
    return w


SCENES = {"sunlight": sunlight}
