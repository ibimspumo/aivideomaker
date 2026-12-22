"""Original articulated paper puppets. Feet or waterline at the origin."""

from math import sin

from engine.story2d import gradient

INK = "0b1020"
GOLD = "ffc968"


def lantern(g, t, lit):
    g.oval(INK, 0, 9, 10, 15, 3)
    g.box(INK, -15, 18, 30, 42, 4)
    g.box("506269", -11, 23, 22, 32, 2)
    if lit:
        g.glow(0, 37, 132 + 6 * sin(14 * t), "faffb43b", "60ff831c", "00ff9414")
        g.box("ffbf43", -11, 23, 22, 32, 2)
        g.path(
            "ffffdb",
            (-6, 50),
            (-9, 39, 3 + 3 * sin(16 * t), 27),
            (1, 39, 12, 49, 3, 52),
        )
    g.path(INK, (-19, 22), (-8, 12), (9, 12), (19, 22))
    g.box(GOLD if lit else "55656a", -12, 19, 24, 2)
    g.box(INK, -18, 57, 36, 5, 2)
    for x in (-9, 9):
        g.box("9f17141a", x, 22, 2, 34)


def keeper(g, t, lit, walk=0, look=0, puff=False):
    for side in (-1, 1):
        dx = side * (13 + walk * 12)
        dy = min(0, side * walk * 9)
        g.path(INK, (side * 11, -66), (dx + 4, -32 + dy), (dx, -9 + dy), stroke=17)
        g.box(INK, dx - 11, -15 + dy, 32, 15, 6)
        g.box("626277", dx - 10, -20 + dy, 18, 3)
    with g.at(0, 3 * abs(walk) + 1.4 * sin(t * 3)):
        # Oilskin, storm flap, buttons and a wind-blown belt.
        g.path(INK, (-28, -142), (26, -143), (45, -49), (-53, -50))
        g.path(
            gradient(-143, -50, "ffcd4a", "cf5915"),
            (-25, -139),
            (23, -139),
            (41, -53),
            (-47, -54),
        )
        g.path("9c3d21", (-27, -137), (-15, -95), (-19, -55), (-47, -54))
        g.path("8d371b", (20, -131), (28, -54), stroke=2)
        for y in (-117, -97, -77):
            g.oval(INK, 16, y, 3)
        g.path(
            INK, (-22, -127), (-32 - walk * 16, -93), (-26 - walk * 25, -73), stroke=25
        )
        g.path(
            "ea8523",
            (-22, -127),
            (-32 - walk * 16, -93),
            (-26 - walk * 25, -78),
            stroke=19,
        )
        g.path(INK, (29, -116), (46, -96), (75, -115), stroke=24)
        g.path("ffb632", (29, -116), (46, -96), (66, -111), stroke=18)
        with g.at(77, -114, 1, 7 * walk + 3 * sin(4 * t)):
            lantern(g, t, lit)
        with g.at(0, -153, 1, look * 16):
            g.path(
                INK,
                (-37, 14),
                (-70, -48, -32, -99, 17, -91),
                (51, -87, 62, -55, 62, -32),
                (54, 10, 26, 18),
            )
            g.path(
                gradient(-92, 10, "ffdf74", "dc6514"),
                (-34, 10),
                (-66, -46, -32, -94, 17, -87),
                (47, -84, 56, -58, 59, -32),
                (44, 9, 22, 14),
            )
            g.oval(INK, 16, -31, 40, 43)
            g.oval("c37653", 22, -27, 35, 36)
            g.oval("ffd396" if lit else "dcaa86", 29, -29, 30, 34)
            g.path(
                INK,
                (-21, -37),
                (-4, -79, 42, -72, 57, -56),
                (29, -57),
                (13, -39),
                (13, -50),
                (-8, -20),
            )
            g.path(
                "ffbc39",
                (-30, -56),
                (3, -86, 57, -83, 70, -53),
                (40, -60, 1, -57, -30, -44),
            )
            g.path("ffed97", (-22, -55), (23, -72, 68, -53), stroke=2)
            g.oval("e8946e", 15, -13, 8, 4)
            for x in (21, 48):
                if t % 3.8 < 0.11 or puff:
                    g.path(INK, (x - 6, -30), (x + 6, -30), stroke=3)
                else:
                    g.oval("fff7db", x, -30, 10, 12)
                    g.oval(INK, x + 4, -30 + look * 4, 5, 8)
                    g.oval("ffffff", x + 5, -33 + look * 4, 1.5)
                g.path(INK, (x - 6, -45), (x + 4, -47), stroke=3)
            g.oval(INK, 42, -9, 4 if puff else 6, 5 if puff else 2)
        g.path(
            "9a2c28",
            (-14, -144),
            (-55, -125, -67, -148 + 7 * sin(6 * t), -101, -133),
            (-84, -128),
            (-93, -116),
            (-43, -125, -49, -96, -14, -144),
        )
        g.path("f24732", (-30, -148), (0, -129, 33, -144), stroke=13)
        if lit:
            g.glow(65, -88, 104, "58ffbc36", "00ff9922")


def ferryman(g, t, ghost=True):
    """High prow, patched shroud, carved mask and a pivoting sculling oar."""
    edge = "74d7ca" if ghost else "d8944c"
    with g.at(0, 3 * sin(2 * t)):
        with g.at(0, -114, 1, 4 * sin(t * 2)):
            g.path(
                INK,
                (-73, 96),
                (-36, 41, -62, -65, -15, -108),
                (31, -126, 64, -27, 73, 71),
                (110, 103),
            )
            for i in range(7):
                x = -46 + i * 16
                g.path(
                    "193141" if ghost else "653328",
                    (x, 83),
                    (x * 0.47, -61),
                    (x + 10, 84),
                )
            with g.at(-12, -99, 1, -6 + 4 * sin(2 * t)):
                g.path(
                    INK,
                    (-48, 16),
                    (-51, -71, -14, -72, 0, -103),
                    (15, -73, 62, -51, 49, 12),
                    (30, 63),
                    (-25, 89),
                )
                g.path(
                    edge,
                    (-48, 16),
                    (-51, -71, -14, -72, 0, -103),
                    (-4, -74, -46, -44, -48, 16),
                )
                g.path(
                    "294253",
                    (0, -99),
                    (5, -56, 58, -32, 45, 24),
                    (41, -13, 8, -27, -12, -30),
                )
                g.path(
                    "9fbaad",
                    (-40, -17),
                    (-21, -31, 20, -21, 25, -10),
                    (12, 34),
                    (-15, 58),
                    (-33, 23),
                )
                g.path(
                    "d9d4b0",
                    (-40, -17),
                    (-21, -31, -10, -26, -8, -27),
                    (-15, 58),
                    (-33, 23),
                )
                for x in (-28, 4):
                    g.oval(INK, x, 0, 9, 13)
                    if ghost:
                        g.glow(x, 0, 23, "cbff6015", "00ff3821")
                        g.oval("ffdb75", x, 0, 3, 5)
                    g.path(INK, (x - 3, 6), (x, 24), (x + 2, 7))
                for i in range(-2, 3):
                    g.path(
                        INK,
                        (-15 + i * 4, 28),
                        (-15 + i * 3, 40 - abs(i) * 2),
                        stroke=1.6,
                    )
                for side in (-1, 1):
                    for j in range(3):
                        x = side * (24 + 7 * j)
                        g.path(
                            "537677",
                            (x, 20),
                            (x + 9 * sin(t + j), 62 + j * 13),
                            (x + 2, 27),
                        )
            g.path(INK, (33, -44), (8, -10), (-68, -21), stroke=19)
            with g.at(-68, -21, 1, -19 + 13 * sin(2 * t)):
                g.box("8c6650", -4, -119, 8, 302)
                g.box("d09855", -3, -119, 1, 285)
                g.path(
                    INK,
                    (-4, 126),
                    (-13, 151),
                    (-12, 203),
                    (12, 195),
                    (9, 148),
                    (4, 126),
                )
            for j in range(4):
                g.path(
                    "c1c6a9",
                    (-58, -26 + j * 4),
                    (-74, -28 + j * 4),
                    (-76, -24 + j * 4),
                    stroke=3,
                )
        g.path(
            INK,
            (-196, -101),
            (-134, -44, 115, -26, 183, -65),
            (164, -10),
            (128, 0),
            (-114, 0),
            (-155, -15),
        )
        g.path(edge, (-196, -101), (-134, -44, 115, -26, 183, -65), stroke=3)
        for y in (-34, -24, -14):
            g.path("334659", (-150, y - 10), (-50, y + 5, 158, y), stroke=2)
        g.oval(edge, -152, -53, 12, 8)
        g.oval(INK, -154, -53, 4, 7)
        g.path(edge, (-179, -82), (-169, -46, -126, -38), stroke=2)
