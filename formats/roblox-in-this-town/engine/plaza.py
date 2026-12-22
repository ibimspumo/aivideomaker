from props import *
from town_timing import *
import random
from functools import lru_cache

STONE = "eedaba"
RED = "df4142"
TRIM = "fff2d6"


def streetlamp(n, color="ffedc8", power=0, radius=14):
    for y, r, h in [(0.23, 0.83, 0.44), (0.809, 0.573, 1.05), (4.566, 0.268, 6.661), (7.52, 0.438, 0.23)]:
        n.cyl(0, y, 0, r, h, INKBLUE, "metal", k="stick")
    n.box(0, 8.16, 0, 0.852, 1.039, 0.86, color, "glow" if power else "lit")
    if power:
        n.light(0, 8.16, 0, color, radius, power)
    for i in [-1, 1]:
        for j in [-1, 1]:
            n.box(i * 0.445, 8.162, 0.45 * j, 0.086, 1.093, 0.084, INKBLUE, r=0)
    n.box(0, 7.621, 0, 1.098, 0.149, 1.115, INKBLUE)
    n.box(0, 8.685, 0, 1.184, 0.157, 1.174, INKBLUE)
    n.cyl(0, 8.972, 0, 1.599, 0.531, INKBLUE, "metal", k="cone")
    n.ball(0, 9.331, 0, 0.27, 0.39, 0.272, GOLD, "metal", detail="pearl")


@lru_cache(None)
def oak(variant):
    w = World()
    n = w.root
    rng = random.Random(variant)
    n.cyl(0, 2.669, 0, 0.855, 5.336, "805334", "wood", k="stick")
    for i in range(5):
        k = n.at(ry=72 * i + variant * 21)
        k.line((0, 2.135, 0), (1.256, 5.843, 0.414), 0.471, "895a3e", "wood")
    for i in range(15):
        ang = 2.4 * i
        ht = 5.81 + 4.19 * i / 15.0 + rng.random() * 0.62
        d = 2.029 - i / 9.0
        n.ball(
            cos(ang) * d,
            ht,
            sin(ang) * d,
            rng.uniform(3.2, 5.1),
            rng.uniform(3.4, 5.33),
            rng.uniform(3.0, 4.57),
            tint(
                ["86be38", "58ab3b", "81ac32", "65be52"][variant % 4], 0.74 + 0.024 * i + rng.random() * 0.087
            ),
            "leaf",
            detail="clump",
            ry=i * 133,
            rx=11 * i,
        )
    return w.finish()


def tree(n, x, z, s=1, i=0):
    n.at(x, 0, z, ry=i * 18, s=s).paste(oak(i % 4))


def flag(n, x, y, z, c="ff5760", a=0, s=1):
    t = n.at(x, y, z, ry=a, s=s)
    t.cyl(0, 3.8, 0, 0.081, 7.6, CREAM, "metal", k="stick")
    t.ball(0, 7.652, 0, 0.219, 0.227, 0.212, GOLD, "metal", detail="pearl")
    t.box(1.545, 6.411, 0, 2.956, 1.852, 0.073, c, "cloth")
    for i in [-1, 1]:
        t.tile(1.492, 6.405, i * 0.044, 1.167, 1.177, icon("star", "fff2e1"), ry=90 - 90 * i)


def hall(n):
    # Staircase, ionic columns, city seal, clock tower and brass lamps
    n.box(0, 7.798, -4.679, 35.9, 15.596, 10.899, "c46644", "brick", r=0.051)
    for row, ht in enumerate((0.213, 0.475, 0.741, 1.012)):
        n.box(
            0, ht * 0.5, 2.499 - row * 0.449, 36.308 - 0.235 * row, ht, 5.019 - 0.231 * row, "e8d2ba", "stone"
        )
    for i in (-1, 1):
        n.box(i * 13.141, 8.659, -1.288, 9.349, 16.923, 6.06, "d6794b", "brick", r=0.028)
        for y in (1.127, 9.482, 16.761):
            n.box(i * 13.064, y, -1.238, 9.859, 0.721, 6.68, TRIM, "stone")
        for j in [-1, 0, 1]:
            for k in [4.828, 12.854]:
                x = 13.099 * i + j * 2.514
                n.box(x, k, 1.803, 2.143, 4.676, 0.276, STONE, "stone")
                n.box(x, k, 1.98, 1.813, 4.256, 0.153, "37758d", "glass")
                n.box(x, k, 2.064, 1.81, 0.138, 0.093, TRIM, "wood")
                n.box(x, k, 2.073, 0.107, 4.321, 0.099, TRIM, "wood")
                n.box(x, k - 2.31, 2.039, 2.308, 0.199, 0.481, TRIM, "stone")
        n.box(i * 13.129, 17.684, -1.127, 9.973, 0.634, 6.713, "34435d", "metal")
        flag(n, 13.728 * i, 17.931, 0.278, TEAL if i < 0 else PINK, 45, 1.16)
    for i in [-7.861, -4.813, 4.813, 7.861]:
        n.box(i, 1.49, 2.373, 1.854, 1.019, 1.814, TRIM, "stone")
        n.cyl(i, 6.529, 2.364, 1.232, 9.81, "fbedc9", "stone")
        for y in [2.171, 10.813]:
            n.cyl(i, y, 2.364, 1.591, 0.338, "fbf6db", "stone")
            n.cyl(i, y + 0.29, 2.364, 1.367, 0.207, STONE, "stone")
        n.box(i, 11.419, 2.364, 1.896, 0.568, 1.913, TRIM, "stone")
    n.box(0, 4.406, 0.781, 8.108, 6.875, 0.634, "7f432d", "wood")
    for s in (-1, 1):
        n.box(1.784 * s, 4.243, 1.132, 3.358, 6.432, 0.351, "a55b39", "wood")
        n.box(1.784 * s, 5.372, 1.337, 2.816, 3.539, 0.187, "32637c", "glass")
        n.box(0.501 * s, 3.6, 1.506, 0.126, 1.208, 0.26, "ffc25a", "metal")
        n.box(1.784 * s, 2.419, 1.337, 2.826, 1.782, 0.155, "7a3928", "wood")
    n.box(0, 12.137, 1.988, 18.783, 1.244, 3.977, TRIM, "stone")
    n.box(0, 12.819, 1.795, 19.085, 0.316, 4.539, "ce9957", "stone")
    n.draw("tri", 0, 15.246, 1, 19.301, 4.953, 6.471, "f9e3b9", "stone")
    n.draw("tri", 0, 15.277, 4.418, 17.761, 3.745, 0.314, "ebb674", "stone")
    word(n, 0, 14.817, 4.623, 8.722, 1.459, "CITY HALL", "713625", mat="print")
    n.box(0, 18.285, -1.298, 6.263, 9.473, 5.63, "be543d", "brick")
    n.box(0, 22.882, -1.355, 6.762, 0.555, 6.043, TRIM, "stone")
    n.cyl(0, 25.322, -1.292, 8.423, 4.917, "35485c", "metal", k="cone")
    clock(n, 0, 19.875, 1.917, 2.281, 8, 2)
    flag(n, 0, 27.478, -1.254, "e8573c", 22, 0.794)


def shop(n, theme, seed=0):
    name, color, accent, aw = theme
    ra = random.Random(seed)
    ht = ra.choice([15.48, 20.56, 22.918])
    n.box(0, ht * 0.5, -4.753, 16.26, ht, 9.5, color, "brick" if seed % 3 == 0 else "wall", r=0)
    n.box(0, 0.499, 0.028, 16.27, 1, 0.424, tint(color, 0.713), "stone")
    for i in [-1, 1]:
        n.box(i * 7.884, ht * 0.5, 0.146, 0.421, ht, 0.358, tint(color, 1.15), "stone")
        n.box(i * 4.454, 3.578, 0.192, 5.783, 5.69, 0.343, TRIM, "wood")
        n.box(i * 4.454, 3.572, 0.437, 5.332, 5.232, 0.196, "4987a8", "glass")
        n.box(i * 4.454, 3.584, 0.579, 0.125, 5.421, 0.107, accent)
        n.box(i * 4.454, 5.286, 0.579, 5.432, 0.184, 0.174, accent)
        n.box(i * 4.454, 0.789, 0.507, 6.076, 0.216, 0.817, accent, "stone")
    n.box(0, 3.167, 0.225, 2.553, 6.362, 0.537, accent)
    n.box(0, 3.52, 0.524, 2.138, 4.671, 0.179, "2d5a77", "glass")
    n.box(-0.71, 2.64, 0.681, 0.138, 0.921, 0.135, YOLK, "metal")
    for s in range(-5, 6):
        n.box(s * 1.41, 6.836, 1.278, 1.414, 0.233, 2.841, aw if s % 2 == 0 else TRIM, "cloth", rx=14, r=0)
        n.box(s * 1.41, 6.245, 2.617, 1.414, 0.657, 0.165, aw if s % 2 == 0 else TRIM, "cloth", r=0.041)
    board(n, 0, 8.88, 0.54, 14.091, 2.681, name, accent, frame=TRIM)
    for j in range(1 + (ht > 17)):
        for k in range(4):
            x = 3.82 * (k - 1.5)
            h = 12.697 + j * 5.31
            n.box(x, h, 0.189, 2.745, 3.939, 0.339, TRIM, "stone", r=0)
            n.box(x, h, 0.381, 2.368, 3.634, 0.171, "284275" if (k + j) % 3 != 0 else "efbb70", "glass", r=0)
            n.box(x, h + 0.248, 0.5, 2.416, 0.164, 0.094, TRIM, r=0)
            n.box(x, h, 0.5, 0.136, 3.76, 0.083, TRIM, r=0)
            n.box(x, h - 1.995, 0.443, 3.061, 0.266, 0.87, TRIM, "stone", r=0)
    for y in [ht - 1.0, ht]:
        n.box(0, y, -4.55, 16.88, 0.425, 10.474, TRIM, "stone", r=0)
    n.box(0, ht + 0.341, -4.62, 16.449, 0.331, 10.041, accent, "metal")
    if seed % 2:
        n.box(1, ht + 1.452, -5, 5.05, 2.163, 3.842, "5f7284", "metal")


def car(n, c):
    n.box(0, 0.998, 0, 3.98, 1.397, 7.388, c, "plastic", r=0.169)
    n.box(0, 1.982, -0.361, 3.49, 1.689, 4.627, c, "plastic", r=0.316)
    n.box(0, 2.072, -0.28, 3.58, 1.22, 4.68, "295776", "glass", r=0.138)
    n.box(0, 2.765, -0.36, 3.598, 0.285, 4.628, c, "plastic", r=0.106)
    for dx in [-1, 1]:
        n.box(dx * 1.789, 2.137, -0.5, 0.123, 1.41, 0.2, c)
        for i in (-1, 1):
            n.cyl(1.905 * dx, 0.636, 2.266 * i, 1.399, 0.494, "242539", "plastic", rz=90, k="stick")
            n.cyl(2.162 * dx, 0.636, 2.266 * i, 0.857, 0.071, "b5c5ce", "metal", rz=90, k="stick")
            n.box(1.414 * dx, 1.15, 3.69 * i, 0.758, 0.409, 0.124, "fff5ca" if i > 0 else PINK, "lit")
            n.box(1.717 * dx, 2.137, (-0.31 + 2.199 * i), 0.207, 1.217, 0.189, c, "plastic")
    n.box(0, 0.844, 3.741, 1.622, 0.416, 0.081, INKBLUE)
    n.box(0, 0.531, 3.771, 3.75, 0.191, 0.185, "beb9a8", "metal")


def string(n, x, y, z, length, tilt=0):
    q = n.at(x, y, z, ry=tilt)
    old = None
    for i in range(29):
        a = i / 28
        h = -1.52 * abs(sin(a * pi * 2))
        xx = length * (a - 0.5)
        if old:
            q.line(old, (xx, h, 0), 0.044, "342953", "plain", k="box")
        old = xx, h, 0
        q.draw(
            "tri",
            xx,
            h - 0.702,
            0,
            length / 30.0,
            1.43,
            0.063,
            ["e84952", "1abbd3", "fdb843", "faf0cd"][i % 4],
            "cloth",
            rz=180,
        )


@lru_cache(None)
def plaza():
    w = World()
    n = w.root
    ra = random.Random(331)
    n.box(0, -0.653, 0, 247, 0.66, 223, "65bb3c", "leaf", r=0)
    n.box(0, -0.481, 3, 68, 0.49, 101, "62606a", "road", r=0)
    for i in range(-6, 7):
        for j in range(-6, 10):
            n.box(
                i * 3.351,
                -0.128,
                3.351 * j,
                3.339,
                0.252,
                3.339,
                tint(["e3ceb5", "e5cdaf", "d7c1aa", "ead3b1"][ra.randrange(4)], ra.uniform(0.974, 1.019)),
                "stone",
                r=0.009,
            )
    for side in (-1, 1):
        n.box(31.062 * side, -0.144, 0, 5.027, 0.276, 94, "dab898", "stone", r=0)
        n.box(28.753 * side, -0.146, 0, 0.443, 0.201, 94, "fff0d3", "stone")
        n.box(22.082 * side, -0.087, 3, 0.559, 0.329, 68, "fff0d3", "stone")
        for j in range(-5, 8):
            n.box(25.274 * side, -0.213, j * 6.817, 0.181, 0.027, 3.82, "ffeeac", r=0)
        for j in range(-2, 3):
            name = [
                "COFFEE",
                "BARBER",
                "ARCADE",
                "SKATES",
                "MOTEL",
                "PIZZA",
                "BAKERY",
                "SUNSET",
                "SODA",
                "RADIO",
            ][(j + 2) + (0 if side > 0 else 5)]
            c, aw = [
                ("77a6c3", "236786"),
                ("df6c51", "bd303e"),
                ("edab58", "a9373f"),
                ("82b63b", "379a75"),
                ("c46a5a", "903438"),
            ][(j + 4 + side) % 5]
            shop(
                n.at(32.942 * side, 0, 16.536 * j - 1.471, ry=-90 * side),
                (name, c, aw, aw),
                (j + 3) * 17 + side,
            )
            tree(n, 29.8 * side, 16.536 * j + 5.113, 1.35 + (j % 3) * 0.153, j + 3 + (side == 1))
            streetlamp(n.at(19.356 * side, 0, j * 15.07 + 3.683))
        for j in [-1, 0, 1, 2]:
            n.box(16.929 * side, 0.415, 12.518 * j - 0.131, 3.739, 0.829, 5.873, STONE, "stone", r=0.099)
            n.box(16.929 * side, 0.827, 12.518 * j - 0.131, 3.417, 0.157, 5.627, "593427", "stone")
            tree(n, 16.929 * side, 12.518 * j - 0.131, 1.1 + (j % 3) * 0.199, j + 2 + (side == 1))
            for k in range(7):
                n.ball(
                    side * 16.976 + ra.uniform(-1.41, 1.4),
                    1.349,
                    12.518 * j + ra.uniform(-2.44, 2.3),
                    2.058,
                    1.718,
                    2.31,
                    tint("58ad41", ra.uniform(0.83, 1.21)),
                    "leaf",
                    detail="clump",
                )
            if j:
                car(
                    n.at(25.059 * side, -0.21, j * 18 + side * 3, ry=-90 + 90 * side),
                    ["f5493c", "4791e9", "ffc02f", "6de8d6"][j % 4],
                )
    hall(n.at(0, 0, -21.5))
    for side in (-1, 1):
        shop(
            n.at(side * 26.1, 0, -23),
            (
                "BOOKS" if side > 0 else "MARKET",
                "6fc2b8" if side > 0 else "f3b145",
                "387670" if side > 0 else "963244",
                "e35d41",
            ),
            28,
        )
        tree(n, 20.51 * side, -17.57, 1.541, 2 + side)
        for k in range(3):
            shop(
                n.at(side * (k * 16.518 + 8.248), 0, 39.981, ry=180),
                (["CINEMA", "GYM", "CAFÉ"][k], ["ff9950", "52ae94", "be747b"][k], "314778", "d46a72"),
                k + 6,
            )
    string(n, 0, 18.156, -12.289, 38.213)
    string(n, 0, 14.597, 30.526, 38.43)
    for i in range(46):
        a = i * 2.39
        r = 75 + ra.random() * 33
        n.ball(
            cos(a) * r,
            -6,
            sin(a) * r,
            57,
            35 + ra.random() * 54,
            56,
            tint("60a976", 0.88 + 0.23 * ra.random()),
            "leaf",
            detail="clump",
        )
    for i in range(17):
        a = i * 2.4
        b = n.at(95 * sin(a), 23 + ra.random() * 27, 101 * cos(a), ry=i * 81)
        for j in range(6):
            b.ball(
                ra.uniform(-12, 12),
                ra.uniform(-1.3, 1.9),
                ra.uniform(-7, 7),
                18.3,
                6 + ra.random() * 9,
                13,
                "fffaf0",
                "lit",
                detail="rock",
            )
    return w.finish()
