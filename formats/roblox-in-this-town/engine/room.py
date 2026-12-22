from props import *

# Ground plane Y=0, gaming chair at 0,0. Front of main wardrobe Z=-5.12
BRASS = "e7ab4c"
PINE = "c68349"
PANEL = "874626"
WALL = "539db2"
BORDER = "f3e5bf"


def outside(n, x, y, z):
    r = n.at(x, y, z)
    for k in range(3):
        b = r.at(k * 18 - 18, -1, -21 - k * 4)
        b.box(0, 5, 0, 17, 13, 9, ["ffbb58", "da5b4b", "39b4be"][k], "wall")
        b.draw("tri", 0, 13.512, 0, 18, 4, 10, "895047", "plain")
        for j in range(4):
            for j2 in range(2):
                b.box(j * 4 - 6, 3.8 + j2 * 4.77, 4.61, 2.38, 3, 0.203, "ffecda")
                b.box(j * 4 - 6, 3.8 + j2 * 4.77, 4.763, 2.085, 2.715, 0.167, "23629b", "glass")
    for k in range(9):
        r.ball(-15 + k * 4, 4 + 4 * cos(k * 8), -17, 7, 9, 7, "6ead48", "leaf", detail="clump")


def window(n, x, y, z, width, height, *, curtains=False):
    q = n.at(x, y, z)
    for i in [-1, 1]:
        q.box(i * width * 0.5, 0, 0.063, 0.355, height + 0.517, 0.372, BORDER, "wood")
        q.box(0, i * height * 0.5, 0.087, width + 0.319, 0.355, 0.368, BORDER, "wood")
        if curtains:
            q.box(
                width * 0.445 * i,
                0,
                0.56,
                width * 0.148,
                height + 1.094,
                0.32,
                "f7b348",
                "cloth",
                rz=-3 * i,
                r=0.105,
            )
            for j in range(4):
                q.box(
                    (width * 0.387 + 0.339 * j) * i,
                    -0.12,
                    0.726,
                    0.321,
                    height + 0.784,
                    0.352,
                    ("f9b845" if j % 2 == 0 else "df8836"),
                    "cloth",
                    rz=-3 * i,
                    r=0.112,
                )
            q.box((width * 0.461) * i, -1.05, 0.974, 1.505, 0.264, 0.17, "f5e7b6", "cloth", r=0.039)
    q.box(0, 0, 0.082, 0.14, height, 0.203, "fff6d7")
    q.box(0, 0.29, 0.098, width, 0.155, 0.187, "fff6d7")
    q.box(0, -height * 0.5, 0.263, width + 0.86, 0.316, 0.91, "f8ebd1", "wood")
    if curtains:
        q.cyl(0, height * 0.5 + 0.52, 0.68, 0.141, width + 2.25, "613529", "metal", rz=90)
    outside(q, 0, -y, 0)


def wall(n, wid, height, c=WALL, *, opening=None):
    if opening:
        x, h, width, hh = opening
        a = x - width * 0.5 + wid * 0.5
        b = wid * 0.5 - x - width * 0.5
        n.box(-(wid - a) * 0.5, height * 0.5, -0.136, a, height, 0.273, c, "wall")
        n.box((wid - b) * 0.5, height * 0.5, -0.136, b, height, 0.273, c, "wall")
        n.box(x, (h - hh * 0.5) * 0.5, -0.136, width, h - hh * 0.5, 0.273, c, "wall")
        n.box(x, (height + h + hh * 0.5) * 0.5, -0.136, width, height - h - hh * 0.5, 0.273, c, "wall")
        window(n, x, h, 0.053, width, hh, curtains=True)
    else:
        n.box(0, height * 0.5, -0.136, wid, height, 0.273, c, "wall")
    n.box(0, 0.974, 0.039, wid, 1.948, 0.123, tint(c, 0.73), "wall")
    for i in range(-int(wid / 2) + 1, int(wid / 2)):
        n.box(i, 1, 0.123, 0.032, 1.82, 0.044, tint(c, 0.62), "wood")
    for y, h in [(0.14, 0.28), (1.926, 0.16), (height - 0.16, 0.371)]:
        n.box(0, y, 0.178, wid, h, 0.271, BORDER, "wood")


def shelf(n, x, z):
    q = n.at(x, 0, z)
    for i in [-1, 1]:
        q.box(i * 2.39, 3.246, 0, 0.198, 6.491, 1.48, "814225", "wood")
    for i in range(5):
        q.box(0, 0.281 + i * 1.516, 0, 4.91, 0.158, 1.461, PINE, "oak")
    for j in range(4):
        books(q, -2.16, 0.366 + j * 1.516, 0.07, [11, 6, 9, 3][j], seed=j * 7)
        if j % 2 == 0:
            for l in range(3):
                paperback(
                    q,
                    1.412,
                    0.478 + j * 1.516 + l * 0.216,
                    0.051,
                    ["3562b8", "fcf2d5", "f15345"][l],
                    tilt=6 * l,
                )
        else:
            q.box(
                0.612,
                1.036 + j * 1.516,
                0,
                2.144,
                1.198,
                1.211,
                ["ffb955", "529bb2"][j // 2],
                "cloth",
                r=0.037,
            )
            q.box(0.612, 1.318 + j * 1.516, 0.627, 0.74, 0.209, 0.061, "2c3c4e", "metal")
    plant(q, -1.5, 6.44, -0.06, 0.827, "fff0d9", "8ece55")
    q.box(1.043, 7.143, 0.05, 1.516, 1.39, 0.19, "ffefba", rx=-7)
    q.tile(1.043, 7.143, 0.157, 1.33, 1.2, icon("paw", "f3a043", "a3d8e6"), "print", rx=-7)


def bed(n):
    n.box(0, 0.643, 0, 5.739, 1.284, 8.209, PINE, "wood", r=0.085)
    n.box(0, 1.336, 0, 5.645, 0.812, 8.167, "fff4de", "cloth", r=0.206)
    n.box(0, 1.737, 0.98, 5.869, 0.532, 6.563, "253e85", "cloth", r=0.162)
    for i in range(8):
        n.box(0, 2.013, -1.48 + i * 0.757, 5.68, 0.016, 0.112, "3f6eb7", "cloth", r=0)
    n.box(0, 2.095, -1.478, 5.854, 0.294, 1.295, "70bce3", "cloth", r=0.137)
    n.box(0, 2.026, -3.119, 4.004, 0.691, 1.62, "fff0bd", "cloth", ry=-4, r=0.259)
    n.box(0, 1.56, -4.191, 5.997, 3.112, 0.375, "8a4524", "wood", r=0.07)
    for s in (-1, 1):
        n.box(s * 2.867, 1.72, -4.198, 0.319, 3.43, 0.433, PINE, "wood")
        n.ball(s * 2.866, 3.598, -4.198, 0.488, 0.468, 0.471, PINE, "wood", detail="pearl")


def closet(n):
    n.box(0, 3.797, -2.166, 6.765, 7.57, 0.352, "3b232b", "wood")
    for i in [-1, 1]:
        n.box(i * 3.276, 3.8, -1.101, 0.289, 7.591, 2.36, "9b512e", "wood")
        n.box(i * 3.238, 3.771, 0.141, 0.32, 7.29, 0.336, "c57537", "wood")
        n.box(2.819 * i, 1.895, -0.806, 0.568, 3.425, 0.93, "4c2533", "wood")
    n.box(0, 0.183, -1, 6.913, 0.352, 2.669, "8f4e2d", "wood")
    n.box(0, 7.493, -1, 7.09, 0.364, 2.733, "935633", "wood")
    n.box(0, 7.748, -1, 7.279, 0.245, 2.832, PINE, "wood")
    n.cyl(0, 6.971, -1, 0.094, 6.343, "e7b252", "metal", rz=90)
    for i in range(5):
        s = 1 if i % 2 else -1
        n.box(
            s * (2.411 + 0.213 * (i // 2)),
            5.143,
            -1.068,
            0.183,
            2.961,
            1.513,
            ["2659ab", "9f345d", "996532", "9bdec2", "73c351"][i],
            "cloth",
        )
    for i in range(2):
        p = n.at(-1.882 + i * 3.25, 8.356, -1.122, ry=4 - 10 * i)
        p.box(0, 0, 0, 2.379, 1.029, 1.882, ["437589", "ad6541"][i], "cloth")
        p.box(0, 0.498, 0, 2.488, 0.216, 1.946, ["31596b", "8e4a31"][i], "cloth")
        p.box(0, 0.075, 0.965, 0.85, 0.348, 0.061, "ffefdb")


def doors(n, f):
    for i in [-1, 1]:
        open = pop(f, 487 + (i > 0), 496 + (i > 0), 0.55)
        a = -i * 134 * open + i * (0.94 * sin((f - 478) * 1.75) * pulse(f, 475, 483, 489))
        p = n.at(3.097 * i, 0, 0.171, ry=a).at(-i * 1.541, 0, 0)
        p.box(0, 3.842, 0, 3.071, 6.975, 0.298, "b56735", "wood", r=0.053)
        for y, h in [(2.146, 2.679), (5.4, 3.05)]:
            p.box(0, y, 0.173, 2.54, h, 0.083, "874327", "wood", r=0.016)
            p.box(0, y, 0.218, 2.356, h - 0.202, 0.079, "cc8245", "wood", r=0.024)
            p.box(0, y, 0.239, 2.142, h - 0.395, 0.085, "b9703a", "wood", r=0.024)
        p.box(-i * 1.138, 3.568, 0.201, 0.328, 0.87, 0.123, "794322", "metal", r=0.046)
        p.cyl(-i * 1.142, 3.71, 0.327, 0.134, 0.276, BRASS, "metal", rx=90, k="stick")
        p.ball(-i * 1.142, 3.71, 0.499, 0.37, 0.354, 0.373, "ffb740", "metal", detail="pearl")


def light_chain(n, x0, x1, y, z):
    prior = None
    for i in range(19):
        s = i / 18
        x = x0 + (x1 - x0) * s
        ht = y - 0.83 * abs(sin(s * 2 * pi))
        q = (x, ht, z)
        if prior:
            n.line(prior, q, 0.03, "40312c", "cloth")
        prior = q
        n.line(q, (x, ht - 0.175, z), 0.055, DK)
        n.ball(
            x,
            ht - 0.253,
            z,
            0.151,
            0.22,
            0.151,
            ("ffd898", "ffebbd", "ffc563")[i % 3],
            "glow",
            detail="pearl",
        )


def poster(n, x, y, z, w, h, bg, mark, s="", rot=0):
    q = n.at(x, y, z, rz=rot)
    q.box(0, 0, 0, w, h, 0.115, "efdfb7", "wood", r=0.021)
    q.box(0, 0, 0.064, w - 0.204, h - 0.194, 0.057, bg, "wall")
    q.tile(0, 0.16, 0.101, w * 0.685, w * 0.688, icon(mark, "ffe496"))
    if s:
        word(q, 0, -h * 0.372, 0.108, w * 0.825, 0.418, s, "fff1c6", mat="print")


@lru_cache(None)
def build_room(kind="base"):
    w = World()
    n = w.root
    # Parquet, staggered boards and a woven circle rug
    rng = random.Random(67)
    for j in range(19):
        for i in range(4):
            n.box(
                (i - 1.5) * 7.99 + (-2.0 + 4 * (j % 2)),
                -0.12,
                j * 1.078 - 7.396,
                7.983,
                0.236,
                1.074,
                tint("be7f45", rng.uniform(0.904, 1.079)),
                "oak",
                r=0.005,
            )
    n.box(0, -0.35, 1, 39, 0.2, 22, "563325")
    n.cyl(-0.76, 0.011, 0.11, 9.253, 0.021, "144577", "cloth")
    n.cyl(-0.76, 0.026, 0.11, 8.802, 0.014, "90d9d2", "cloth")
    n.cyl(-0.76, 0.035, 0.11, 8.558, 0.014, "305a89", "cloth")
    n.cyl(-0.76, 0.046, 0.11, 7.773, 0.014, "2c527b", "cloth")
    wall(n.at(0, 0, -7.91), 24, 11.3, WALL)
    wall(n.at(-12, 0, 1.391, ry=90), 18.6, 11.3, "498f9c", opening=(-3.1, 5.836, 7.7, 5.52))
    wall(n.at(12, 0, 1.391, ry=-90), 18.6, 11.3, "62adbc", opening=(0.0, 6.122, 6.152, 5.241))
    wall(n.at(0, 0, 10.692, ry=180), 24, 11.3, "426d98", opening=(6.76, 5.486, 6.207, 5.754))
    n.box(0, 11.467, 1, 24.3, 0.27, 20.61, "e1cfa9", "stone")
    # Wall visible over the avatar's shoulder
    poster(n, -1.638, 5.692, -7.756, 3.862, 4.785, "2a4690", "bolt", "BOOST", -4)
    poster(n, 9.651, 4.798, -7.767, 3.131, 3.542, "bf4134", "star", "CHAMP", 3)
    shelf(n, -7.347, -6.804)
    bed(n.at(-8.617, 0, -1.612, ry=2))
    plant(n, 9.86, 0, -5.921, 1.438, "a54c33", "60bf52")
    plant(n, -8.173, 0, 7.602, 1.368, "f9c457", "66ac49")
    closet(n.at(4.217, 0, -5.383))
    clock(n, -4.162, 8.128, -7.768, 1.035, 8, 3)
    light_chain(n, -11.691, 11.561, 10.269, -7.21)
    light_chain(n, -10.711, 11.501, 9.773, 10.296)
    q = n.at(0, 0, 10.49, ry=180)
    poster(q, -7.741, 5.226, 0.0, 3.292, 4.717, "214577", "pad", "LEVEL UP", -2)
    q.box(0.583, 7.372, 0.492, 8.691, 0.213, 1.226, "9e572f", "oak")
    books(q, -2.339, 7.5, 0.648, 8)
    plant(q, 3.423, 7.494, 0.546, 0.573, "faac43", "69c657")
    for i in [-1, 1]:
        q.box(i * 2.707, 7.031, 0.368, 0.179, 0.743, 0.717, "533939", "metal", rx=-16)
    for i in range(-2, 3):
        b = q.at(i * 1.14, 5.615 + 0.44 * (i % 2), 0.289, ry=-2 * i)
        b.cyl(0, 0, 0, 1.243, 0.096, "193550", "plastic", rx=90, k="hexlamp")
        b.cyl(
            0,
            0,
            0.065,
            1.101,
            0.066,
            ["22d9fd", "90dbff", "898bff", "f490cb", "ffbe6c"][i + 2],
            "lit",
            rx=90,
            k="hexlamp",
        )
    q.box(-0.094, 1.175, 0.772, 8.19, 2.351, 1.45, "ae6a3b", "wood")
    for j in range(3):
        for i in [-1, 1]:
            q.box(1.961 * i, 0.453 + j * 0.758, 1.578, 3.833, 0.68, 0.163, PINE, "oak")
            q.box(1.961 * i, 0.453 + j * 0.758, 1.704, 0.822, 0.094, 0.084, "583942", "metal")
    for i in range(4):
        paperback(q, -2.89, 2.504 + 0.217 * i, 0.788, [YOLK, BLUE, VIOLET, PINK][i], tilt=(-1) ** i * 12)
    q = n.at(11.822, 0, -4.11, ry=-90)
    poster(q, 0, 5.417, 0, 3.438, 4.432, "d44938", "bolt", "JUMP!", 4)
    return w.finish()


lathe("hexlamp", [(-0.5, 0), (-0.5, 0.5), (0.5, 0.5), (0.5, 0)], 6, False, True)


@lru_cache(None)
def setup(keys="all"):
    w = World()
    n = w.root
    if "chair" in keys or keys in ["all", "face", "title"]:
        chair(n)
    if keys in ["all", "face", "title", "bare", "desk"]:
        computer(n, show=keys not in ("face", "bare"), title=keys == "title")
    return w.finish()


def room(w, f, keys="all", closetTime=None):
    w.hue = "room"
    w.sun = (-0.86, 0.493, 0.16)
    w.shadow = (0.1, 3, 0.38, 26)
    w.extend(build_room())
    w.extend(setup(keys))
    n = w.root
    doors(n.at(4.217, 0, -5.383), f if closetTime is None else closetTime)
    if f >= 238:
        w.hue = "night"
        w.sun = (-0.95, 0.35, 0.148)
        n.light(-6.88, 6.834, 2.657, "ffd697", 11.517, 1.118)
        n.light(5.634, 7.218, 1.855, "ffaf66", 10.631, 0.948)
        n.light(-0.032, 4.584, 3.892, "73caff", 7.884, 0.886)
        n.light(3.853, 4.92, -3.324, "ffcc8d", 5.876, 0.624)
        n.light(-0.549, 8.094, -4.962, "ffb473", 7.342, 0.528)
        n.light(-10.266, 5.926, -0.416, "4c90ff", 7.656, 0.696)
        n.light(-1.616, 3.037, 7.332, "feae86", 6.756, 0.378)
        # A warm bounce from the desk lamp balances the cooler monitor on skin.
        n.light(-1.968, 4.851, 1.381, "ffbd72", 7.634, 0.339)
        n.light(3.627, 5.331, -0.047, "ffd297", 6.521, 0.227)
        return n
    n.light(-6.07, 6.516, 5.078, "ffe2a1", 13.79, 0.661)
    n.light(5.671, 7.692, 0.207, "ffe6c4", 11.892, 0.461)
    n.light(0.141, 4.443, 3.336, "6ad5ff", 6.271, 0.43)
    n.light(4, 4.1, -3.735, "ffe0a6", 7, 0.311)
    n.light(-0.115, 8, -4.9, "ffd875", 7.821, 0.41)
    return n
