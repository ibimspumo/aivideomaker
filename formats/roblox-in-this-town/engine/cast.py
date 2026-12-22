"""Original six-part avatars, Kevin and wardrobe. One pose in, no state carried over."""

from stage import *
from art import *

FAST = True
import random
from functools import lru_cache

NAVY = "16213b"
DK = "101829"
DENIM = "273555"
CREAM = "fff4dc"
BLUE = "188aff"
GOLD = "ffba22"
HERO = "087dfa"
VIOLET = "b454d5"
SILVER = "e6e1d7"
SKIN = "ffd080"
# character name, role, skin, top, trim, hair, headwear
CUSTOM = {
    "hero": ("hero", "ffcf81", HERO, "85f1ff", "412424", "phones"),
    "gran": ("gran", "ffda9d", VIOLET, "f0a3dd", SILVER, "bun"),
    "mayor": ("mayor", "ffca74", "202d53", "dba238", "553022", "tophat"),
}
PEOPLE = [
    ("varsity", "ffcf89", "e94549", "fff2e1", "613422", "cap"),
    ("chef", "ce8855", "fff6e3", "ec3548", "342135", "chef"),
    ("skater", "f5b477", "27cd95", "103d43", "202335", "hair"),
    ("jacket", "ffda9d", "ff9a17", "fff1ce", "ad482b", "ponytail"),
    ("varsity", "995d3e", "6b53e4", "f5edff", "241925", "phones"),
    ("jacket", "f4c27e", "e9658f", "f5cbb4", "ffcb64", "hair"),
    ("varsity", "ffcf81", "2abccc", "fbffef", "783d21", "beanie"),
    ("uni", "ad6844", "31476e", "f4b52b", "2b2034", "police"),
    ("skater", "f9c17a", "53b847", "183667", "472d2b", "cap"),
    ("jacket", "ffd5a1", "dc5d37", "efe365", "9f4038", "pony"),
    ("skater", "e69c56", "447bea", "fdaf51", "2a1c30", "hair"),
    ("varsity", "ce8756", "198f8e", "f9ecdb", "402129", "beanie"),
    ("uni", "ffcb91", "f6b830", "303448", "85431f", "hardhat"),
    ("jacket", "8c502f", "198fca", "e2f4ff", "231c2e", "ponytail"),
    ("skater", "ffda85", "e9564b", "ffd98c", "ffe0a6", "hair"),
    ("varsity", "b3713f", "7161bc", "ffe063", "26162b", "cap"),
    ("skater", "ffb765", "328381", "1d394f", "ffac42", "hair"),
    ("jacket", "ffc384", "c33260", "ffbabe", "402429", "beanie"),
    ("uni", "ffe098", "3658c6", "f0a731", "a96c23", "police"),
    ("chef", "b0673a", "f4eee0", "f46057", "332233", "chef"),
]


def recipe(name):
    return CUSTOM[name] if name in CUSTOM else PEOPLE[int(name) % len(PEOPLE)]


def make_meshes():
    paths = [
        ((-0.25, 0.68, 0.01), (-0.21, 0.86, 0.54), (-0.25, 0.35, 0.76), (-0.61, 0.03, 0.56), 0.215),
        ((-0.26, 0.69, 0.01), (-0.23, 0.87, 0.51), (-0.17, 0.41, 0.81), (-0.36, 0.15, 0.71), 0.208),
        ((-0.15, 0.67, 0.0), (-0.12, 0.91, 0.58), (0.12, 0.48, 0.74), (0.0, 0.24, 0.715), 0.204),
        ((-0.2, 0.67, 0.0), (-0.005, 1.0, 0.48), (0.27, 0.39, 0.7), (0.50, 0.147, 0.55), 0.177),
        ((-0.10, 0.72, 0.01), (0.40, 0.98, 0.30), (0.47, 0.37, 0.57), (0.71, 0.133, 0.28), 0.19),
        ((0.02, 0.669, 0.03), (0.44, 0.94, -0.02), (0.59, 0.53, 0.27), (0.73, 0.30, 0.454), 0.18),
        ((-0.28, 0.65, 0.02), (-0.7, 0.67, 0.2), (-0.48, 0.46, 0.56), (-0.76, 0.18, 0.38), 0.167),
        ((-0.29, 0.64, 0.04), (-0.77, 0.57, 0.0), (-0.61, 0.21, 0.23), (-0.72, -0.09, 0.24), 0.146),
        ((0.15, 0.66, 0.01), (0.79, 0.76, -0.07), (0.61, 0.14, 0.27), (0.78, -0.04, 0.16), 0.166),
        ((-0.21, 0.63, -0.18), (-0.39, 0.68, -0.2), (-0.78, 0.5, -0.4), (-0.73, 0.14, -0.27), 0.21),
        ((-0.1, 0.63, 0.03), (-0.07, 0.92, -0.27), (0.46, 0.79, -0.26), (0.60, 0.54, -0.54), 0.21),
        ((-0.23, 0.59, 0.12), (-0.58, 0.89, 0.28), (-0.67, 0.67, 0.18), (-0.78, 0.75, 0.03), 0.108),
        ((-0.19, 0.65, 0.02), (-0.33, 0.84, 0.12), (-0.13, 1.05, 0.05), (0.068, 0.98, -0.048), 0.088),
        ((-0.11, 0.65, 0), (0.09, 0.8, -0.05), (0.51, 0.91, -0.16), (0.61, 0.87, -0.25), 0.11),
    ]
    for i, (*points, r) in enumerate(paths):
        a = path4(*points, 11)
        tube(
            "bang" + str(i),
            a,
            [r * u for u in [0.48, 0.87, 1.0, 1, 0.96, 0.91, 0.81, 0.68, 0.47, 0.23, 0.012]],
            9,
            front=(0, 0.35, 1.0),
            ratio=0.66,
        )
    for i in range(5):
        a = path4(
            (-0.13 + i * 0.08, 0.62, 0.2),
            (-0.17 + i * 0.175, 0.71, 0.67),
            (0.33 + i * 0.055, 0.47, 0.68 - i * 0.053),
            (0.646, 0.05, 0.255 - i * 0.076),
            10,
        )
        tube("roll" + str(i), a, [0.13 * u for u in [0.64, 1, 1, 1, 1, 1, 1, 0.91, 0.62, 0.25]], 10)
    for i in range(2):
        a = path4((0, -0.17, 0.633), (0.17, -0.17, 0.73), (0.32, -0.34, 0.66), (0.53, -0.154, 0.54), 12)
        tube(
            "stache" + str(i),
            [(x * (1 if i else -1), y, z) for x, y, z in a],
            [0.015, 0.064, 0.084, 0.085, 0.081, 0.08, 0.07, 0.061, 0.041, 0.027, 0.016, 0.002],
            10,
        )
    a = [(0.791 * cos(i * pi / 20), 0.005 + 1.00 * sin(i * pi / 20), -0.08) for i in range(21)]
    tube("cans", a, [0.083] * len(a), 10, ratio=1.55)
    a = path4((-1.36, -0.09, -0.09), (-0.88, 0.8, -0.15), (0.7, 0.74, -0.08), (1.36, -0.09, -0.1), 18)
    tube("kitHeadset", a, [0.099] * len(a), 9, ratio=1.5)


make_meshes()


def headset(n, accent="5beaff", speaker=True):
    n.mesh("cans", NAVY, "plastic")
    n.at(0, 0.026, -0.008, s=(1.03, 1.024, 0.55)).mesh("cans", GOLD, "metal")
    for s in (-1, 1):
        n.cyl(0.695 * s, 0.0, -0.009, 0.60, 0.21, "1b1b2e", "cloth", rz=90)
        n.cyl(0.813 * s, 0.01, -0.009, 0.535, 0.184, "172039", "metal", rz=90)
        n.cyl(0.922 * s, 0.01, -0.009, 0.462, 0.056, accent, "lit", rz=90)
        n.cyl(0.954 * s, 0.01, -0.009, 0.376, 0.05, "203056", "metal", rz=90)
        n.tile(s * 0.983, 0.01, -0.009, 0.235, 0.235, icon("bolt", "ffbd27"), "panel", ry=90 * s)
    if speaker:
        n.line((-0.848, -0.116, 0.147), (-0.811, -0.373, 0.565), 0.042, "152038", "metal")
        n.line((-0.81, -0.372, 0.565), (-0.516, -0.396, 0.732), 0.042, "152038", "metal")
        n.ball(-0.505, -0.396, 0.741, 0.215, 0.126, 0.118, "23283a", "cloth", rz=-8)
        n.ball(-0.478, -0.375, 0.801, 0.046, 0.039, 0.017, "ffc317", "glow", detail="pearl")


def hair(n, col, style, variant=0):
    n.ball(0, 0.432, -0.085, 1.45, 0.804, 1.39, col, "hair")
    if style != "bun":
        n.ball(0, 0.498, 0.078, 1.452, 0.594, 1.272, col, "hair")
    n.ball(0, 0.099, -0.367, 1.41, 1.31, 0.815, tint(col, 0.8), "hair")
    for i in range(7):
        a = -78 + 26 * i
        s = n.at(ry=180 + a)
        s.ball(
            0,
            0.117,
            0.575,
            0.412,
            1.103,
            0.339,
            tint(col, 0.94 + 0.08 * cos(i * 27)),
            "hair",
            rz=15,
            detail="pearl",
        )
        s.draw("cone", 0, -0.315, 0.574, 0.35, 0.42, 0.247, tint(col, 0.92), "hair", rz=173)
    for s in (-1, 1):
        n.ball(0.584 * s, 0.04, 0.021, 0.25, 0.792, 0.51, col, "hair", rz=6 * s)
    if style == "bun":
        for i in range(5):
            for j in [-1, 1]:
                n.at(0, 0, -0.03, s=(j, 1, 1)).mesh(
                    "roll" + str(i), tint(col, 0.96 + 0.052 * cos(2 * i)), "hair"
                )
        n.ball(0, 0.88, -0.264, 0.86, 0.842, 0.817, col, "hair")
        for i in range(8):
            n.at(ry=i * 45).ball(0, 0.84, 0.0, 0.32, 0.5, 0.5, tint(col, 0.98), "hair", detail="pearl")
        n.cyl(0, 0.715, -0.27, 0.867, 0.11, "845199", "cloth")
        n.ball(0.28, 1.14, -0.12, 0.278, 0.234, 0.282, "faf8ef", "hair", detail="pearl")
    elif style in ("pony", "ponytail"):
        n.ball(0, 0.057, -0.403, 1.5, 1.85, 0.769, col, "hair")
        n.ball(0, 0.551, -0.68, 0.707, 0.653, 0.573, tint(col, 1.2), "hair")
        for s in [-1, 1]:
            n.ball(s * 0.639, -0.174, 0.05, 0.46, 1.65, 0.70, col, "hair", rz=6 * s)
        for i in range(1, 5):
            n.mesh("roll" + str(i), tint(col, 0.94 + i * 0.02), "hair")
    elif style in ("hair", "phones"):
        m = n.at(0, 0, -0.01, ry=variant * 6, s=(-1 if variant == 2 else 1, 1, 1))
        for i in range(14):
            m.mesh("bang" + str(i), tint(col, 1.07 + 0.125 * cos(i * 27.3)), "hair")
    else:
        for i in [0, 1, 3, 4, 7]:
            n.at(0, 0.01, -0.032, s=(1.0, 0.89, 1.0)).mesh(
                "bang" + str(i), tint(col, 0.97 + 0.09 * cos(i)), "hair"
            )


def glasses(n, color="552841"):
    for i in (-1, 1):
        n.hoop(0.244 * i, 0.065, 0.647, 0.217, color, "plastic")
        n.line((i * 0.476, 0.073, 0.64), (i * 0.646, 0.06, 0.02), 0.047, color, "metal")
        n.line((i * 0.476, 0.075, 0.645), (i * 0.53, 0.118, 0.63), 0.041, color, "metal")
        n.line((i * 0.25 - 0.129, 0.141, 0.682), (i * 0.25 - 0.068, 0.19, 0.68), 0.018, "fff6d2", "lit")
    n.line((-0.064, 0.077, 0.649), (0.064, 0.077, 0.649), 0.042, color, "metal")


def hat(n, kind, top, trim):
    if kind == "tophat":
        n.cyl(0, 0.607, -0.008, 1.94, 0.118, "12172a", "plastic")
        n.cyl(0, 1.068, -0.052, 1.46, 0.995, "19223e", "cloth")
        n.cyl(0, 1.55, -0.052, 1.532, 0.09, "171e30", "plastic")
        n.cyl(0, 0.816, -0.052, 1.477, 0.24, "dc3c3a", "cloth")
        n.cyl(0, 0.699, -0.052, 1.49, 0.052, "ffbd33", "metal")
        n.cyl(0, 0.855, 0.688, 0.36, 0.065, "ffbb37", "metal", rx=90)
        n.tile(0, 0.855, 0.727, 0.305, 0.305, icon("star", "fff2a1"), "panel")
    elif kind == "chef":
        n.cyl(0, 0.69, 0, 1.49, 0.59, "fffaf0", "cloth")
        for i in range(6):
            n.at(ry=i * 60).ball(0, 1.053, 0.479, 0.891, 0.851, 0.86, "fffdf4", "cloth", detail="pearl")
    elif kind == "beanie":
        n.ball(0, 0.688, 0, 1.584, 1.097, 1.57, top, "cloth")
        n.cyl(0, 0.483, 0, 1.59, 0.334, tint(top, 0.85), "cloth")
        n.ball(0, 1.236, 0, 0.331, 0.354, 0.354, trim, "cloth", detail="pearl")
        n.tile(0, 0.51, 0.802, 0.313, 0.32, icon("star", trim))
    elif kind in ("cap", "hardhat", "police"):
        n.ball(0, 0.493, -0.02, 1.588, 1.034, 1.56, top, "cloth")
        n.cyl(0, 0.474, 0, 1.583, 0.236, tint(top, 1.05), "cloth")
        n.cyl(0, 0.455, 0.611, 1.49, 0.08, top if kind != "police" else DK, "plastic", rx=4, d=1.18)
        n.tile(0, 0.696, 0.729, 0.323, 0.32, icon("bolt" if kind == "cap" else "star", trim))
        if kind == "hardhat":
            n.box(0, 0.832, 0, 0.109, 0.42, 1.1, tint(top, 1.03), "plastic", r=0.051)
            n.box(0, 0.697, 0, 0.122, 0.42, 1.571, tint(top, 1.03), "plastic", r=0.057)


@lru_cache(None)
def headwear(name, loose=False):
    role, skin, top, trim, col, kind = recipe(name)
    w = World()
    n = w.root
    hair(n, col, kind, 0 if role in CUSTOM else int(name) % 3)
    if not loose:
        hat(n, kind, top, trim)
    if kind == "phones":
        headset(n)
    if role == "mayor":
        for i in (-1, 1):
            n.ball(i * 0.582, -0.134, 0.222, 0.234, 0.19, 0.21, skin, "skin", detail="pearl")
    if role == "gran":
        for i in (-1, 1):
            n.ball(i * 0.63, -0.288, 0.097, 0.171, 0.187, 0.178, "ffc536", "metal", detail="pearl")
    return w.finish()


@lru_cache(None)
def outfit(name):
    w = World()
    n = w.root
    role, skin, top, trim, col, kind = recipe(name)
    n.box(0, 0, 0, 2, 2, 1, top, "cloth", r=0.027)
    n.box(0, -0.907, 0, 2.01, 0.167, 1.01, tint(top, 0.854), "cloth", r=0.015)
    if role in ("hero", "skater"):
        n.ball(0, 0.765, -0.317, 2.031, 0.86, 1.217, tint(top, 0.81), "cloth")
        n.cyl(0, 0.957, 0, 1.295, 0.181, tint(top, 0.73), "cloth", d=1.082)
        n.box(0, -0.562, 0.508, 1.206, 0.417, 0.047, tint(top, 0.953), "cloth", r=0.022)
        n.box(0, -0.357, 0.533, 0.84, 0.031, 0.023, tint(top, 0.77), "cloth")
        for i in [-1, 1]:
            n.box(i * 0.493, -0.509, 0.541, 0.026, 0.354, 0.015, tint(top, 0.727), "cloth", rz=32 * i)
            n.line((0.825 * i, 1.0, 0.487), (0.25 * i, 0.805, 0.569), 0.118, tint(top, 1.12), "cloth")
            n.line((0.27 * i, 0.81, 0.56), (0.363 * i, 0.315 + 0.112 * i, 0.565), 0.036, CREAM, "cloth")
            n.cyl(0.363 * i, 0.297 + 0.112 * i, 0.564, 0.048, 0.133, "e6b15b", "metal")
            n.ball(0.27 * i, 0.815, 0.565, 0.084, 0.07, 0.05, DK, "plastic", detail="pearl")
        n.tile(
            0,
            0.175,
            0.54,
            0.689,
            0.749,
            icon("bolt" if role == "hero" else "star", GOLD if role == "hero" else trim),
        )
    elif role == "mayor":
        n.draw("tri", 0, 0.512, 0.51, 1.29, 0.975, 0.046, "f9f2dd", "cloth", rz=180)
        for i in [-1, 1]:
            n.box(0.373 * i, 0.563, 0.549, 0.21, 1.02, 0.053, "36456b", "cloth", rz=-i * 33)
            n.box(0.798 * i, 0.98, 0, 0.414, 0.13, 1.054, "f2b743", "metal")
        n.box(0, 0.59, 0.575, 0.177, 0.65, 0.058, "d7323d", "cloth", rz=0)
        n.box(0, 0.811, 0.58, 0.221, 0.218, 0.065, "f44948", "cloth", rz=45)
        n.box(0, 0, 0.614, 0.295, 2.51, 0.05, trim, "cloth", rz=-43)
        n.box(0.083, -0.085, 0.644, 0.057, 2.52, 0.012, "fff2b0", "cloth", rz=-43)
        n.cyl(0.5, 0.374, 0.661, 0.52, 0.06, "ffbb25", "metal", rx=90)
        n.tile(0.5, 0.374, 0.698, 0.46, 0.45, icon("star", "fff195"))
        for j in range(3):
            n.cyl(0.46, -0.195 - 0.252 * j, 0.546, 0.118, 0.061, "ffc347", "metal", rx=90, k="stick")
    elif role == "gran":
        n.box(0, 0, 0.51, 0.802, 1.98, 0.034, "ffefd6", "cloth")
        for i in (-1, 1):
            n.box(i * 0.403, 0, 0.532, 0.108, 1.991, 0.051, trim, "cloth")
            n.box(i * 0.725, -0.48, 0.532, 0.481, 0.42, 0.045, tint(top, 0.89), "cloth", r=0.02)
            n.box(i * 0.723, -0.294, 0.554, 0.501, 0.073, 0.035, trim, "cloth")
            n.tile(i * 0.72, -0.505, 0.561, 0.239, 0.23, icon("flower", "ffe3f1"))
            for j in range(8):
                u = j / 8
                n.ball(
                    i * (0.585 * (1 - u) + 0.06),
                    1.012 - 0.616 * sin(u * 1.52),
                    0.565,
                    0.111,
                    0.111,
                    0.111,
                    "fff3d4",
                    "plastic",
                    detail="pearl",
                )
        n.cyl(0, 0.184, 0.575, 0.647, 0.123, "f6b638", "metal", rx=90)
        n.cyl(0, 0.184, 0.654, 0.538, 0.097, "641838", "metal", rx=90)
        n.cyl(0, 0.184, 0.722, 0.461, 0.107, "ff2342", "plastic", rx=90)
        n.tile(0, 0.184, 0.781, 0.308, 0.32, icon("alert", "fff3cb"), "panel")
        for j in range(3):
            n.cyl(0, -0.315 - j * 0.234, 0.561, 0.097, 0.04, "cf783f", "metal", rx=90, k="stick")
    elif role == "chef":
        n.box(0, 0.802, 0.523, 1.99, 0.186, 0.053, trim, "cloth")
        n.draw("tri", 0, 0.549, 0.551, 0.444, 0.611, 0.063, trim, "cloth", rz=180)
        for j in range(3):
            for i in (-1, 1):
                n.cyl(i * 0.28, 0.213 - 0.335 * j, 0.527, 0.12, 0.064, DK, "plastic", rx=90, k="stick")
    else:
        n.box(0, -0.07, 0.51, 0.738, 1.836, 0.035, trim if role != "uni" else top, "cloth")
        for i in (-1, 1):
            n.box(i * 0.392, -0.02, 0.54, 0.085, 1.909, 0.051, tint(top, 0.8), "cloth")
        if role == "uni":
            n.box(0, -0.622, 0.535, 2.019, 0.23, 0.088, DK, "cloth")
            n.box(0, -0.622, 0.591, 0.338, 0.2, 0.05, trim, "metal")
            n.box(0.59, 0.181, 0.533, 0.598, 0.306, 0.05, tint(top, 0.72), "cloth")
        n.tile(-0.635, 0.338, 0.551, 0.416, 0.425, icon("star" if role == "uni" else "bolt", trim))
    return w.finish()


@lru_cache(None)
def sleeve(name):
    role, skin, top, trim, _, _ = recipe(name)
    w = World()
    n = w.root
    col = trim if role == "varsity" else top
    n.box(0, -0.614, 0, 1, 1.578, 1, col, "cloth", r=0.026)
    n.box(0, -1.34, 0, 1.018, 0.183, 1.018, tint(col, 0.81), "cloth", r=0.016)
    n.box(0, -1.616, 0, 0.982, 0.443, 0.982, skin, "skin", r=0.034)
    if role in ("hero", "uni", "varsity", "mayor", "skater"):
        n.box(0, -0.25, 0, 1.012, 0.11, 1.012, trim, "cloth")
        n.box(0, -0.403, 0, 1.013, 0.051, 1.013, trim, "cloth")
    if role == "gran":
        n.box(0, -1.236, 0, 1.022, 0.18, 1.022, trim, "cloth")
        n.tile(0, -0.4, 0.51, 0.481, 0.48, icon("flower", "ffdcde"))
    return w.finish()


@lru_cache(None)
def pants(name):
    role, skin, top, trim, col, kind = recipe(name)
    color = {"gran": "51365c", "mayor": "18223c", "hero": "273859"}.get(
        role, "38355d" if kind in ("cap", "hair") else "364565"
    )
    w = World()
    n = w.root
    n.box(0, -0.868, 0, 0.993, 1.736, 0.996, color, "cloth", r=0.021)
    n.box(0, -1.651, 0, 0.998, 0.178, 1.013, tint(color, 0.753), "cloth")
    n.box(0, -1.819, 0.051, 0.994, 0.319, 1.105, DK if role != "gran" else "744469", "plastic", r=0.04)
    n.box(0, -1.939, 0.052, 1.0, 0.122, 1.111, CREAM if role != "mayor" else "121a29", "plastic", r=0.021)
    if role == "hero" or role == "skater":
        n.box(0, -1.804, 0.61, 0.949, 0.128, 0.043, top, "plastic")
        n.box(0, -1.702, 0.622, 0.489, 0.129, 0.027, "edf9ff", "cloth", r=0.009)
        n.box(0, -0.864, 0.501, 0.868, 0.526, 0.054, tint(color, 0.812), "cloth", r=0.021)
        n.box(0, -0.701, 0.537, 0.692, 0.055, 0.034, tint(color, 1.268), "cloth", rz=3)
    return w.finish()


def actor(
    parent,
    name,
    x=0,
    y=0,
    z=0,
    yaw=0,
    *,
    t=0,
    scale=1,
    mood="smile",
    head=(0, 0, 0),
    body=(0, 0, 0),
    arms=None,
    legs=None,
    seat=False,
    walking=0,
    phase=0,
    speak=0,
    blink=None,
    specs=None,
    earphones=False,
    prop=None,
    detail=True,
    legwear=None,
    hat_motion=(0.0, 0.0),
):
    # Pivots match squared rigid arms, a 2 x 2 torso, and two independent 1 x 2 legs.
    role, skin, top, trim, col, kind = recipe(name)
    n = parent.at(x, y, z, ry=yaw, s=scale)
    if blink is None:
        blink = ((t + phase * 0.56 + 0.1 * (1 + len(str(name)))) % 3.13) < 0.082 and mood not in [
            "baffled",
            "gasp",
            "laugh",
            "sweat",
        ]
    if name in CUSTOM:
        parent.world.meta.setdefault("faces", []).append((name, mood, speak, blink))
    step = sin(phase)
    sway = sine(t, 0.71, phase + 1.6)
    base = (1.87 if seat else 2.0) + 0.013 * sway + abs(step) * 0.127 * walking
    hip = n.at(0, base, 0)
    trunk = hip.at(rx=body[0] + sway * 0.56, ry=body[1], rz=body[2] + step * 2.9 * walking)
    torso = trunk.at(0, 1, 0)
    torso.paste(outfit(name))
    neck = trunk.at(0, 2.025, 0, rx=head[0] - 0.75 * sway, ry=head[1] + 1.21 * sway, rz=head[2]).at(
        0, 0.62, 0
    )
    neck.mark(str(name))
    neck.draw(
        "head",
        0,
        0,
        0,
        1,
        1,
        1,
        skin,
        "face",
        tex=face(
            mood,
            role == "gran",
            1 if mood in ["baffled", "sweat", "huh", "gasp", "deadpan"] and speak == 2 else speak,
            blink,
        ),
    )
    # Let the top hat keep its momentum at the gavel strike and the landing.
    loose = FAST and role == "mayor"
    neck.paste(headwear(name, loose))
    if role == "mayor":
        for i in range(2):
            neck.at(0, 0.051 + (0.0, 0.044, 0.052, 0.04)[speak], 0.095, s=(0.878, 0.905, 0.866)).mesh(
                "stache" + str(i), "442317", "hair"
            )
    if loose:
        lift, tilt = hat_motion
        hat(neck.at(0.002 * tilt, lift, 0, rz=tilt, rx=-tilt * 0.46), kind, top, trim)
    if specs is not None:
        f = specs
        glasses(neck.at(0, (1 - f) * 0.575, 0.127 * sin(pi * f), rx=-(1 - f) * 17, rz=-9 * (1 - f)))
    if earphones:
        headset(neck, "ffc43e", False)
    if arms is None:
        arms = [(-7 + side * step * 43 * walking + 3 * sway, 0, side * (3 + sway * 1.65)) for side in (-1, 1)]
    if legs is None:
        legs = [
            (-88 if seat else -side * step * 36 * walking, side * 1, side * (1 if not seat else 3))
            for side in (-1, 1)
        ]
    hands = []
    feet = []
    for j, side in enumerate((-1, 1)):
        shoulder = trunk.at(1.502 * side, 1.831, 0, *arms[j])
        shoulder.paste(sleeve(name))
        hands.append(shoulder.at(0, -1.62, 0))
        foot = hip.at(0.505 * side, 0, 0, *legs[j])
        foot.paste(legwear if legwear is not None else pants(name))
        feet.append(foot)
    return dict(root=n, torso=torso, head=neck, hand=hands, legs=feet)


def cat(
    n,
    t=0,
    mood="happy",
    head=(0, 0, 0),
    *,
    cans=False,
    play=0,
    blink=False,
    bite=0,
    paw=0,
    tailSide=1,
    pad=None,
):
    # The little orange tabby is recognizable by his lightning-shaped forehead stripes.
    orange = "f79328"
    light = "ffb44c"
    patch = "fff1cc"
    stripe = "c65a20"
    black = "22132a"
    n.box(0, 0.60, -0.18, 1.415, 1.194, 1.532, orange, "plastic", r=0.091)
    n.box(0, 0.602, 0.593, 0.884, 1.07, 0.062, patch, "plastic", r=0.028)
    for i in (-1, 1):
        n.box(0.552 * i, 0.313, -0.556, 0.62, 0.554, 0.974, orange, r=0.084)
        n.box(0.645 * i, 0.222, -0.248, 0.433, 0.38, 0.427, patch, r=0.051)
        if i == 1 and pad is not None:
            # The white paw stays horizontal on the spring-loaded cap, independent of the body tilt.
            wrist = Node(n.world).at(*pad)
            wrist.box(0, 0.134, 0, 0.49, 0.273, 0.602, patch, "plastic", r=0.058)
            for k in (-1, 0, 1):
                wrist.box(k * 0.132, 0.099, 0.302, 0.026, 0.097, 0.019, "dda98c", r=0.005)
            base = n.pos(0.555, 1.055, 0.459)
            tip = wrist.pos(0, 0.226, -0.093)
            delta = tip - base
            L = np.linalg.norm(delta)
            fore = Node(n.world).at(
                *((base + tip) * 0.5),
                rx=math.degrees(math.atan2(-delta[2], -delta[1])),
                rz=math.degrees(math.asin(delta[0] / L)),
            )
            fore.box(0, 0, 0, 0.446, L + 0.108, 0.414, orange, "plastic", r=0.068)
            wrist.mark("Paw", (0, 0, 0), 0.21, "prop")
            continue
        lean = (0.064 + 0.079 * sin(t * 11.04)) if i == 1 else -0.028
        p = n.at(
            0.496 * i + lean * play,
            0.879 + 0.13 * play,
            0.423 + 0.192 * play,
            rx=(-52 + 3.4 * sine(t, 4.0)) * play + (0.46 * paw if i == 1 else 0),
            rz=i * (3 + 3 * play),
            s=(1, 1 + 0.264 * play, 1),
        )
        p.box(0, -0.331, 0.016, 0.455, 0.821, 0.513, orange, "plastic", r=0.058)
        p.box(0, -0.742, 0.074, 0.471, 0.273, 0.58, patch, "plastic", r=0.055)
        for k in [-1, 0, 1]:
            p.box(k * 0.122, -0.771, 0.365, 0.026, 0.097, 0.019, "dda98c", r=0.005)
    n.box(0, 1.049, -0.129, 1.54, 0.18, 1.555, "138ec7", "cloth", r=0.061)
    n.cyl(0, 1.026, 0.721, 0.284, 0.105, "ffc529", "metal", rx=90)
    n.tile(0, 1.026, 0.782, 0.182, 0.172, icon("paw", "95401b"))
    prev = (0.34 * tailSide, 0.437, -0.623)
    for i in range(10):
        a = i / 9
        pt = (
            tailSide * (0.45 + 1.55 * sin(a * 2.06)),
            0.46 + 0.47 * sin(a * 6.28 - 2.9) + a * 1.7,
            -0.76 + sin(t * 5 + a * 3) * 0.51 * a,
        )
        n.line(
            prev,
            pt,
            0.367,
            patch if i >= 8 else (stripe if i in (3, 6) else orange),
            "plastic",
            k="box",
            depth=0.329,
        )
        n.ball(
            *pt, 0.369, 0.366, 0.334, patch if i >= 8 else (stripe if i in (3, 6) else orange), detail="pearl"
        )
        prev = pt
    h = n.at(0, 1.84 + 0.035 * sine(t, 0.99), 0.192, rx=head[0], ry=head[1], rz=head[2])
    h.mark("Kevin", (0, 0, 0.19), 1.6)
    h.box(0, 0, 0, 1.947, 1.46, 1.538, orange, "plastic", r=0.127)
    for i in [-1, 1]:
        h.draw("tri", i * 0.66, 0.913, 0.09, 0.718, 0.765, 0.753, orange, "plastic", rz=-i * 14)
        h.draw("tri", i * 0.66, 0.881, 0.475, 0.476, 0.554, 0.061, "ff8c83", "plain", rz=-i * 14)
        h.box(0.863 * i, -0.064, 0.717, 0.184, 0.078, 0.096, stripe, rz=8 * i, r=0.018)
        h.box(0.842 * i, -0.228, 0.721, 0.207, 0.079, 0.094, stripe, rz=5 * i, r=0.018)
        h.box(0.183 * i, -0.309, 0.772, 0.449, 0.334, 0.183, patch, "plastic", r=0.085)
        if mood == "wink" and i == 1:
            h.line((0.217, 0.071, 0.803), (0.512, 0.177, 0.803), 0.063, black, "plain", depth=0.042)
            h.line((0.217, 0.071, 0.803), (0.532, -0.031, 0.803), 0.063, black, "plain", depth=0.042)
            h.ball(0.217, 0.071, 0.803, 0.063, 0.063, 0.042, black, "plain", detail="pearl")
        elif blink or mood == "closed":
            h.line((i * 0.225, 0.071, 0.796), (i * 0.523, 0.084, 0.796), 0.048, black, depth=0.03)
        else:
            eyex = i * 0.387
            if mood == "stun":
                h.ball(eyex, 0.078, 0.762, 0.536, 0.585, 0.092, "ffffff", "plain")
                h.ball(eyex, 0.081, 0.817, 0.178, 0.237, 0.046, black, "eye")
            else:
                h.ball(eyex, 0.063, 0.76, 0.273, 0.417, 0.108, black, "eye")
                h.ball(eyex - 0.048, 0.145, 0.818, 0.083, 0.086, 0.02, "fffaf0", "lit", detail="pearl")
                h.ball(eyex + 0.037, -0.016, 0.817, 0.038, 0.038, 0.013, "fffaf0", "lit", detail="pearl")
                if mood == "locked":
                    h.line(
                        (i * 0.203, 0.218, 0.838),
                        (i * 0.57, 0.396, 0.828),
                        0.084,
                        black,
                        "plain",
                        k="box",
                        depth=0.031,
                    )
                if mood == "wink":
                    h.line(
                        (-0.224, 0.337, 0.827),
                        (-0.535, 0.427, 0.82),
                        0.055,
                        black,
                        "plain",
                        k="box",
                        depth=0.026,
                    )
        for j in range(2):
            h.line(
                (i * 0.398, -0.277 - 0.077 * j, 0.868),
                (i * 0.942, -0.226 - 0.22 * j, 0.9),
                0.022,
                "643024",
                k="stick",
            )
        h.line((0, -0.235, 0.882), (0.118 * i, -0.352, 0.884), 0.026, black)
        h.line((0.118 * i, -0.352, 0.884), (0.20 * i, -0.297, 0.881), 0.026, black)
        h.box(0.253 * i, 0.639, 0.755, 0.135, 0.172, 0.051, stripe, rz=8 * i, r=0.02)
    h.box(0, 0.587, 0.748, 0.17, 0.261, 0.073, stripe, r=0.038)
    h.draw("tri", 0, -0.184, 0.892, 0.224, 0.141, 0.064, "ad413c", "plastic", rz=180)
    if bite > 0:
        h.ball(0, -0.426, 0.88, 0.395, 0.269 * bite, 0.098, "44202e", detail="pearl")
        h.ball(0, -0.487, 0.939, 0.193, 0.088 * bite, 0.035, "f97383", detail="pearl")
        if bite > 0.48:
            for s in (-1, 1):
                h.draw("tri", 0.101 * s, -0.388, 0.961, 0.07, 0.131, 0.015, "fff4de", "plain", rz=180)
    if cans:
        h.at(0, 0.605, -0.353, s=(0.865, 0.952, 1.0)).mesh("kitHeadset", DK, "plastic")
        for i in [-1, 1]:
            h.box(1.116 * i, 0.074, -0.039, 0.411, 0.907, 0.89, "1d2645", "plastic", r=0.11)
            h.cyl(i * 1.332, 0.074, -0.039, 0.73, 0.079, "16d6ff", "lit", rz=90)
            h.cyl(i * 1.394, 0.074, -0.039, 0.579, 0.071, "253459", "metal", rz=90)
            h.tile(1.433 * i, 0.074, -0.039, 0.442, 0.442, icon("paw", "ffdf77"), "panel", ry=i * 90)
        h.line((1.29, -0.082, 0.27), (0.965, -0.435, 0.96), 0.061, DK, "plastic")
        h.line((0.962, -0.435, 0.96), (0.581, -0.46, 1.08), 0.055, DK, "plastic")
        h.box(0.56, -0.46, 1.08, 0.305, 0.15, 0.166, DK, "cloth", r=0.067)
    return h
