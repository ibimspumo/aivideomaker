"""Sunlit camera workshop. Geometry is static except for the travelling camera."""

from functools import lru_cache
from math import cos, dist, pi, sin

from stage import World, ellipsoid, lathe, ring, tube


@lru_cache(None)
def shapes():
    ellipsoid("atelier.sample", 80, 48)
    ring("atelier.bead", 0.023, 96, 12)
    lathe(
        "atelier.disk",
        [
            (-0.5, 0),
            (-0.5, 0.48),
            (-0.485, 0.498),
            (-0.47, 0.5),
            (0.47, 0.5),
            (0.485, 0.498),
            (0.5, 0.48),
            (0.5, 0),
        ],
        96,
    )
    lathe(
        "atelier.lens",
        [
            (-0.09, 0),
            (-0.09, 0.43),
            (-0.06, 0.46),
            (0.02, 0.44),
            (0.05, 0.37),
            (0.067, 0.28),
            (0.08, 0.20),
            (0.089, 0.10),
            (0.092, 0),
        ],
        96,
    )
    lathe(
        "atelier.stand",
        [
            (0, 0),
            (0, 0.35),
            (0.012, 0.36),
            (0.041, 0.36),
            (0.052, 0.32),
            (0.075, 0.285),
            (0.13, 0.273),
            (0.14, 0.26),
            (0.14, 0),
        ],
        64,
    )
    # Braided cable from the shutter release to its side mount.
    arc = [(1.74 + 0.23 * sin(pi * i / 32), 1.65 - 0.82 * i / 32, 0.03 + 0.27 * i / 32) for i in range(33)]
    tube("atelier.loop", arc, [0.049] * len(arc), 16)


def camera(n):
    navy, steel, brass, cream = "142435", "d5e0e0", "f7b755", "fff1cf"
    n.box(0, 1.05, 0, 3.38, 2.10, 1.13, navy, "rubber", r=0.17)
    n.box(0, 1.05, 0, 3.44, 2.045, 1.10, steel, "steel", r=0.145)
    n.box(0, 0.94, 0, 3.47, 1.48, 1.16, "e75928", "fabric", r=0.126)
    n.box(0, 1.93, 0, 3.47, 0.52, 1.15, cream, "ceramic", r=0.133)
    for y in (0.202, 1.672):
        n.box(0, y, 0, 3.447, 0.04, 1.142, brass, "brass", r=0.019)
    n.box(0.025, 2.18, -0.03, 1.18, 0.52, 1.02, navy, "rubber", r=0.13)
    n.box(0.025, 2.33, -0.03, 1.19, 0.27, 1.03, steel, "steel", r=0.12)
    n.box(0.025, 2.23, 0.486, 0.77, 0.31, 0.092, navy, "rubber", r=0.06)
    n.box(0.025, 2.23, 0.534, 0.61, 0.184, 0.045, "225363", "clear_glass", r=0.04)
    n.box(-1.105, 1.93, 0.57, 0.81, 0.318, 0.087, navy, "rubber", r=0.065)
    for j in range(12):
        n.box(-1.435 + 0.06 * j, 1.93, 0.619, 0.047, 0.215, 0.035, "f3e8cc", "plastic_gloss", r=0.014)
    n.cyl(1.33, 1.93, 0.587, 0.21, 0.049, brass, "brass", rx=90)
    n.cyl(1.33, 1.93, 0.616, 0.145, 0.029, "c21e16", "plastic_gloss", rx=90)
    # Pin with a six-blade aperture on the leatherette.
    pin = n.at(1.356, 1.33, 0.587)
    pin.cyl(0, 0, 0, 0.393, 0.031, brass, "brass", rx=90)
    pin.cyl(0, 0, 0.021, 0.34, 0.018, navy, "rubber", rx=90)
    for j in range(6):
        pin.at(rz=60 * j).box(0.033, 0.099, 0.034, 0.116, 0.048, 0.01, cream, "ceramic", rz=-30, r=0.004)
    for x, radius in ((-1.17, 0.27), (0.956, 0.222)):
        n.cyl(x, 2.246, 0, 2 * radius, 0.149, brass, "brass")
        n.cyl(x, 2.333, 0, 1.78 * radius, 0.042, navy, "rubber")
        for j in range(32):
            a = 2 * pi * j / 32
            n.cyl(x + radius * sin(a), 2.247, radius * cos(a), 0.022, 0.118, brass, "brass", k="stick")
    n.cyl(1.42, 2.214, 0.18, 0.254, 0.119, "e75128", "plastic_gloss")
    n.box(-1.318, 0.944, 0.566, 0.473, 1.267, 0.238, navy, "rubber", r=0.119)
    for j in range(7):
        n.box(-1.318, 0.522 + j * 0.14, 0.676, 0.34, 0.043, 0.048, "293946", "rubber", r=0.021)
    n.mesh("atelier.loop", navy, "fabric")
    for y, z in ((1.65, 0.03), (0.83, 0.30)):
        n.cyl(1.741, y, z, 0.175, 0.104, steel, "steel", rz=90)

    # The barrel projects towards local +Z, with independent focus and aperture rings.
    barrel = n.at(0.123, 1.024, 0.572)
    for z, diameter, length, color, finish in [
        (0.04, 1.93, 0.12, steel, "steel"),
        (0.151, 1.804, 0.16, navy, "rubber"),
        (0.263, 1.70, 0.117, brass, "brass"),
        (0.419, 1.605, 0.243, navy, "rubber"),
        (0.597, 1.57, 0.158, steel, "steel"),
        (0.692, 1.487, 0.073, navy, "rubber"),
        (0.749, 1.184, 0.062, "263244", "plastic_gloss"),
        (0.786, 0.987, 0.044, "173846", "steel"),
    ]:
        barrel.cyl(0, 0, z, diameter, length, color, finish, rx=90, k="atelier.disk")
    for j in range(80):
        a = 2 * pi * j / 80
        x, y = sin(a), cos(a)
        barrel.cyl(0.803 * x, 0.803 * y, 0.418, 0.044, 0.222, "253244", "rubber", rx=90, k="stick")
        if j % 2 == 0:
            length = 0.081 if j % 10 == 0 else 0.041
            barrel.box(
                0.653 * x, 0.653 * y, 0.732, 0.012, length, 0.009, cream, "ceramic", rz=-360 * j / 80, r=0.002
            )
    for r, z, c in (
        (0.882, 0.218, brass),
        (0.754, 0.674, navy),
        (0.544, 0.777, brass),
        (0.472, 0.809, steel),
    ):
        barrel.hoop(0, 0, z, r, c, "steel" if c == steel else "brass", k="atelier.bead")
    barrel.cyl(0, 0, 0.81, 0.875, 0.017, "0b3f58", "rubber", rx=90)
    for z, diameter, c in (
        (0.832, 0.73, "246372"),
        (0.844, 0.644, "081c34"),
        (0.858, 0.483, "165068"),
        (0.874, 0.406, "061527"),
    ):
        barrel.cyl(0, 0, z, diameter, 0.015, c, "plastic_gloss", rx=90, k="atelier.disk")
    barrel.at(0, 0, 0.893, rx=90).mesh("atelier.lens", "386b77", "clear_glass")
    barrel.cyl(0.813, 0.512, 0.11, 0.056, 0.09, "e5491b", "plastic_gloss", rx=90)


def shelf(n):
    # Repeating this single mesh holds size and incidence angle constant.
    swatches = [
        ("e8eef5", "steel"),
        ("dfa146", "brass"),
        ("137a84", "ceramic"),
        ("eb7254", "silk"),
        ("30485a", "rubber"),
    ]
    n.box(0, 3.51, -1.87, 7.7, 0.206, 1.45, "b56c3b", "timber", r=0.038)
    n.box(0, 3.463, -1.136, 7.67, 0.027, 0.022, "f9bc69", "brass", r=0.009)
    for i, (color, finish) in enumerate(swatches):
        x = (i - 2) * 0.918
        n.at(x, 3.613, -1.843).mesh("atelier.stand", "374251", "rubber")
        n.cyl(x, 3.682, -1.843, 0.63, 0.03, "ecb256", "brass")
        n.ball(x, 4.088, -1.843, 0.845, 0.845, 0.845, color, finish, detail="atelier.sample")
    for x in (-2.72, 2.72):
        n.line((x, 3.435, -1.21), (x, 2.632, -2.61), 0.086, "e6b968", "brass")


def basin(n):
    n.box(0, -0.965, 3.54, 9, 0.16, 5.458, "12475a", "ceramic")
    for i in range(-9, 10):
        for j in range(10):
            color = ("206775", "246d78", "1e6371")[(i * 5 + j * 7) % 3]
            n.box(i * 0.52, -0.886, 1.31 + j * 0.523, 0.508, 0.068, 0.51, color, "ceramic", r=0.013)
    n.box(0, -0.018, 3.34, 8.9, 0.036, 4.62, "36999e", "water", r=0)
    for side in (-1, 1):
        n.box(3.82 * side, -0.41, 3.35, 0.67, 1.17, 4.65, "efdfbc", "stone", r=0.057)


@lru_cache(None)
def built():
    shapes()
    w = World()
    n = w.root
    n.box(0, 3, -2.77, 18, 14, 0.32, "9fc7bf", "wall")
    for i in range(-12, 13):
        n.box(i * 0.473, 3.85, -2.567, 0.106, 12, 0.17, "b1d0c6", "wall", r=0.047)
    # A skylight outside the camera frustum shapes the sunlight on the back wall.
    for i in range(-3, 4):
        n.box(i * 2.85, 7.56, 0.7, 0.29, 0.45, 10, "e8e3d4", "wall", ry=21)
    n.box(0, 7.56, -0.44, 15, 0.34, 0.31, "e8e3d4", "wall")
    n.box(0, -0.29, -0.78, 10, 1.46, 3.64, "204458", "ceramic", r=0.036)
    n.box(0, 0.485, -0.78, 10, 0.21, 3.71, "c07843", "timber", r=0.031)
    n.box(0, 0.391, 1.071, 10, 0.031, 0.034, "edb558", "brass", r=0.014)
    n.box(0, 0.701, 0.085, 4.03, 0.22, 1.88, "fff2d6", "ceramic", r=0.078)
    n.box(0, 0.654, 0.085, 4.031, 0.033, 1.883, "e7ba75", "brass", r=0.016)
    camera(n.at(0, 0.81, 0.027, ry=-5))
    shelf(n)
    basin(n)
    return w.finish()


def atelier(f):
    w = World()
    w.scene = "Atelier"
    w.extend(built())
    w.sun = (-0.81, 0.94, 0.71)
    w.shadow = (0, 2, 0, 13)
    w.root.light(2.7, 4.37, 2.21, "ffe1af", 6.4, 1.7)
    w.root.light(-2.87, 3.07, -0.71, "b4f2ff", 5.5, 1.2)
    w.root.light(-0.74, 2.19, 2.94, "d4f4ff", 3.1, 0.54)
    w.dolly(f / 120, (1.55, 3.43, 11.02, 0, 1.62, 0, 42), (-1.26, 3.7, 10.88, 0, 1.71, 0, 42))
    w.meta["time_seconds"] = f / 30
    w.meta["focus"] = dist(w.eye, (0.02, 1.83, 1.14))
    return w


SCENES = {"atelier": atelier}
