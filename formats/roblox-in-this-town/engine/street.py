"""Shorts camera and physical fixtures on the City Hall sprint course."""

from plaza import *
import numpy as np

SCARLET = "ed2541"
BUTTER = "ffcc41"
MILK = "fff9e8"
OCEAN = "122345"
BERRY = "721735"
ICE = "76f1ff"


def rail(w, f, keys):
    # Each camera path is a piecewise cubic in time. Keep end tangents active on cuts.
    ks = np.asarray(keys)
    t = ks[:, 0]
    pts = ks[:, 1:]
    j = clamp(bisect.bisect_right(t, f) - 1, 0, len(t) - 2)
    u = clamp((f - t[j]) / (t[j + 1] - t[j]))

    def slope(i):
        lo = max(i - 1, 0)
        hi = min(i + 1, len(t) - 1)
        return (pts[hi] - pts[lo]) / (t[hi] - t[lo])

    a = pts[j]
    b = pts[j + 1]
    dt = t[j + 1] - t[j]
    p = (1 - sm(u)) * a + sm(u) * b + ((u**3 - 2 * u * u + u) * slope(j) + (u**3 - u * u) * slope(j + 1)) * dt
    w.camera(p[:3], p[3:6], p[6], p[7] if len(p) > 7 else 0)


def kick(w, i, hit, power=0.17, span=9):
    u = i - hit
    if u == 0:
        w.meta["impact"] = True
    if 0 <= u < span:
        x = power * (1 - u / span) ** 2
        w.eye = v(*w.eye) + v(0.32 * cos(u * 1.72), sin(1.86 * u + 0.8), 0.66 * sin(1.27 * u)) * x
        w.roll += x * 6.6 * cos(u * 1.66)


def bump(w, i, a, b, c, fac=0.1, turn=0, h=0):
    z = pulse(i, a, b, c)
    w.fov *= 1.0 - fac * z
    w.roll += turn * z
    w.aim = v(*w.aim) + v(0, h * z, 0)


def hang(i, a, span):
    u = clamp((i - a) / span)
    return 4 * u * (1 - u)


from snail import snail, slippers, HEEL
from projector import project
from math import degrees, atan2

# The race runs in the -Z direction from the cinema to the clock tower.
START = 90.0
FINISH = 0.0
ASPHALT = "59637a"
CORAL = "e85748"
ICEBLUE = "27ceff"
GUM = "ff62a7"
MUSTARD = "ffbc24"


def cone(n):
    n.box(0, 0.065, 0, 0.864, 0.131, 0.864, "192339", "plastic", r=0.04)
    n.cyl(0, 0.621, 0, 0.71, 1.14, "ff7516", "plastic", k="cone")
    n.cyl(0, 0.48, 0, 0.53, 0.19, "fff6da", "plain", k="stripeCone")
    n.cyl(0, 1.176, 0, 0.133, 0.071, "ec6120", "plastic")


lathe("stripeCone", [(-0.5, 0.5), (0.5, 0.375)], 16, False, True)


def checker(n, w, h, cols=12, rows=2, c=OCEAN, light="fff9ed"):
    for i in range(cols):
        for j in range(rows):
            n.box(
                ((i + 0.5) / cols - 0.5) * w,
                ((j + 0.5) / rows - 0.5) * h,
                0,
                w / cols,
                h / rows,
                0.014,
                light if (i + j) % 2 == 0 else c,
                "plastic",
                r=0,
            )


@lru_cache(None)
def barrier():
    w = World()
    b = w.root
    for side in (-1, 1):
        p = b.at(side * 2.08)
        p.box(0, 0.091, 0, 0.465, 0.181, 1.273, OCEAN, "plastic", r=0.041)
        p.cyl(0, 1.13, 0, 0.163, 2.1, "d4e5e6", "metal", k="stick")
        p.cyl(0, 2.193, 0, 0.232, 0.203, RED, "plastic", k="stick")
    b.box(0, 0.814, 0, 4.963, 0.136, 0.14, "b1bed7", "metal")
    b.box(0, 1.631, 0, 5.013, 0.775, 0.124, "fff5dd", "plastic", r=0.042)
    for i in range(-3, 4):
        for s in (-1, 1):
            b.box(i * 0.688, 1.628, s * 0.068, 0.318, 0.727, 0.018, "ef443a", "plastic", rz=-23, r=0.004)
    return w.finish()


def arch(n, caption):
    for side in (-1, 1):
        a = n.at(side * 6.92, 0, 0)
        a.box(0, 4.36, 0, 0.79, 8.68, 0.928, OCEAN, "metal", r=0.116)
        a.box(0, 0.565, 0, 1.313, 1.11, 1.423, OCEAN, "metal", r=0.152)
        for i in (-1, 1):
            a.box(0, 3.98, i * 0.483, 0.312, 6.543, 0.072, ICEBLUE if caption == "START" else MUSTARD, "lit")
            a.box(0, 1.009, i * 0.724, 1.193, 0.118, 0.043, CORAL, "lit")
        a.cyl(0, 8.49, 0, 0.562, 1.925, "fcc727", "metal")
        a.cyl(0, 9.573, 0, 0.651, 0.296, "fff4cc", "lit")
    a = n.at(0, 8.263, 0)
    a.box(0, 0, 0, 15.791, 2.258, 1.09, OCEAN, "metal", r=0.184)
    for side in [-1, 1]:
        b = a.at(0, 0, 0, ry=90 - 90 * side)
        b.box(
            0,
            0,
            0.565,
            15.41,
            1.925,
            0.176,
            "df2138" if caption == "FINISH" else "16488e",
            "plastic",
            r=0.082,
        )
        word(b, 0, 0, 0.671, 7.452, 1.649, caption, "fff8e4", font="BarlowCondensed-Bold.ttf", pad=0.052)
        for s in (-1, 1):
            checker(b.at(s * 5.724, 0, 0.672), 3.548, 1.756, 6, 3)
            b.box(0, 1.099 * s, 0.529, 14.334, 0.071, 0.056, "ffd039", "lit", r=0.023)


def pennant(n, x, z, c, side):
    p = n.at(x, 0, z, ry=-side * 61)
    p.cyl(0, 4.28, 0, 0.108, 8.56, OCEAN, "metal", k="stick")
    p.ball(0, 8.6, 0, 0.283, 0.283, 0.283, "ffcb51", "metal", detail="pearl")
    p.box(0.779, 6.116, 0, 1.523, 4.759, 0.103, c, "cloth", r=0.041)
    for i in [-1, 1]:
        p.tile(0.754, 6.397, i * 0.066, 1.284, 1.422, icon("bolt", "fff9dd"), "panel", ry=90 - 90 * i)
        for k in range(2):
            p.box(0.773, 4.102 + k * 0.261, i * 0.062, 1.514, 0.106, 0.019, "ffe080", r=0)


def yellow_arrows(n, x, z):
    for j in (-1, 1):
        n.box(x + j * 0.435, 0.019, z, 0.984, 0.008, 0.193, "ffde78", "plain", ry=-23 * j, r=0)


def shop_group(n, side, j):
    themes = [
        ("PIZZA", "de6b49", "b83031", "e33638"),
        ("RECORDS", "70a9af", "185872", "226791"),
        ("SUNNY MARKET", "e7a64e", "834331", "ed513e"),
        ("SODA", "ed8c92", "973060", "e33877"),
        ("ARCADE", "7c629f", "242044", "6544bd"),
        ("BAKERY", "88cdbc", "286b6a", "df5051"),
        ("SKATES", "568bab", "2b4698", "378aa8"),
        ("COFFEE", "ef9c5e", "603d30", "b34226"),
        ("POST", "de8c69", "9c3841", "c83537"),
        ("SPORT", "77c1c4", "14658e", "256aa8"),
    ]
    name = themes[(j + (0 if side == 1 else 5)) % len(themes)]
    z = 16.48 * j - 3.68
    q = n.at(18.14 * side, 0, z, ry=-side * 90)
    shop(q, name, seed=133 + j * 9 + side)
    if name[0] == "ARCADE":
        q.box(0, 8.785, 1.27, 14.04, 3.052, 0.447, "121438", "plastic", r=0.175)
        q.box(0, 8.785, 1.512, 13.787, 2.838, 0.116, "19deff", "lit", r=0.049)
        q.box(0, 8.785, 1.579, 13.468, 2.567, 0.043, "301e65", "plastic", r=0.021)
        word(q, 0, 8.811, 1.613, 9.514, 2.163, "ARCADE", "ffc942", font="Anton-Regular.ttf", pad=0.039)
        for s in (-1, 1):
            q.tile(5.469 * s, 8.779, 1.632, 1.546, 1.556, icon("pad", "fbdcfe"), "panel")
            for k in range(22):
                q.cyl(
                    (k - 10.5) * 0.615,
                    8.795 + 1.414 * s,
                    1.611,
                    0.132,
                    0.066,
                    "fff0cd" if k % 2 else "ff45ba",
                    "glow",
                    rx=90,
                    k="stick",
                )
    if j in [1, 3, 6, 7]:
        streetlamp(n.at(10.633 * side, 0.143, z + 4.4))
    if j != 4:
        p = n.at(12.88 * side, 0.143, z - 6.953)
        p.box(0, 0.25, 0, 2.64, 0.52, 3.83, "e3c39c", "stone", r=0.099)
        p.box(0, 0.534, 0, 2.393, 0.087, 3.58, "513c33", "plain")
        tree(p, 0, 0, 0.968 + (j % 3) * 0.116, j + 3 + side)
    if j % 2 == 0:
        q.box(4.052, 1.093, 4.105, 3.427, 0.294, 1.334, "ad7045", "oak", r=0.04)
        for i in [-1, 1]:
            q.box(4.052 + 1.32 * i, 0.527, 4.105, 0.18, 0.982, 1.084, OCEAN, "metal")


@lru_cache(None)
def avenue(gates=True, autos=True):
    w = World()
    n = w.root
    n.box(0, -0.469, 51, 230, 0.626, 224, "6fbc48", "leaf", r=0)
    n.box(0, -0.271, 48, 38, 0.542, 145, ASPHALT, "road", r=0)
    n.box(0, 0.005, 45, 11.86, 0.008, 121, "ce604e", "road", r=0)
    for x in (-5.987, -0.056, 5.987):
        n.box(x, 0.013, 45, 0.154 if abs(x) > 1 else 0.084, 0.006, 121, "fff8de", "plain", r=0)
    for j in range(-1, 15):
        for s in (-1, 1):
            n.box(s * 8.01, 0.012, j * 7.644, 0.153, 0.009, 3.834, "fff2af", "plain", r=0)
            if j not in (0, 12):
                yellow_arrows(n, s * 3.06, j * 7.644)
    for z in [START, FINISH]:
        checker(n.at(0, 0.033, z, rx=-90), 12.079, 1.196, 20, 2)
        for k in [-1, 1]:
            n.box(0, 0.035, z + k * 0.704, 12.129, 0.026, 0.173, "ffffff", "plastic", r=0.008)
        if gates:
            arch(n.at(0, 0, z), "START" if z else "FINISH")
    rng = random.Random(67)
    for s in (-1, 1):
        n.box(s * 9.728, 0.006, 49, 0.427, 0.261, 135, "f7e3c8", "stone", r=0.023)
        for j in range(-5, 28):
            n.box(
                14.86 * s,
                0.016,
                j * 4.317,
                9.932,
                0.254,
                4.306,
                tint("e7cbab", rng.uniform(0.926, 1.019)),
                "stone",
                r=0.011,
            )
        for j in range(0, 8):
            shop_group(n, s, j)
        for j in range(-1, 20):
            z = j * 5.47 + 1.64
            if j not in (6, 7, 16) and (j < 4 or j > 12):
                n.at(8.76 * s, 0.017, z, ry=-s * 90).paste(barrier())
            if j in (1, 3, 7, 10, 14, 17, 19):
                pennant(n, 9.407 * s, z, "1975d4" if (j + s) % 3 == 1 else SCARLET, s)
            if j in (-1, 1, 2, 4, 8, 10, 12, 16, 18):
                cone(n.at(s * 6.725, 0.013, z))
    for j in (-1, 1):
        string(n, 0, 13.473, 47 + 32 * j, 31.42)
    # The clock tower is at the far end of the actual course.
    n.box(0, 0.06, -16.992, 41, 0.16, 8.381, "ddc2ae", "stone")
    hall(n.at(0, 0.136, -20.4))
    for s in [-1, 1]:
        tree(n, 15.069 * s, -11.97, 1.342, 2 + s)
        shop(
            n.at(8.14 * s, 0.08, 116, ry=180),
            ("CINEMA" if s > 0 else "ICE CREAM", "e0854a", "344778", "e44949"),
            2 * s + 9,
        )
    rng = random.Random(44)
    for i in range(37):
        a = i * 2.39
        r = 110 + rng.random() * 23
        n.ball(
            cos(a) * r,
            -6,
            42 + sin(a) * r,
            58,
            43 + rng.random() * 48,
            59,
            tint("75b27d", 0.87 + 0.185 * rng.random()),
            "leaf",
            detail="clump",
        )
    for i in range(19):
        a = i * 2.4
        b = n.at(83 * sin(a), 23 + rng.random() * 19, 62 + 91 * cos(a), ry=i * 81)
        for j in range(6):
            b.ball(
                rng.uniform(-12, 12),
                rng.uniform(-1.3, 1.9),
                rng.uniform(-7, 7),
                17.3,
                5.8 + rng.random() * 7,
                11,
                "fffaf0",
                "lit",
                detail="rock",
            )
    if autos:
        for i in (0, 1):
            z = 36.4 - 6.97 * i
            car(n.at(-0.34 + 1.1 * i, 0.084, z, ry=90 - 180 * i), "ffbd2b" if not i else "19b3b0")
    return w.finish()


def setstreet(f, scene, center=0, *, gates=True, cars=True):
    w = World()
    w.scene = scene
    w.extend(avenue(gates, cars))
    w.sun = (-0.61, 0.94, 0.384) if center < 20 else (0.53, 0.986, -0.5)
    w.shadow = (0, 3, center, 41)
    w.meta["base"] = 0.718
    return w


def spectators(w, f, center=0, excite=0, skip=()):
    t = f / 30
    for k, (s, z) in enumerate(
        [
            (1, -6),
            (-1, -5),
            (-1, -9),
            (1, 3),
            (-1, 3),
            (1, 9),
            (-1, 12),
            (-1, 21),
            (1, 23),
            (1, 54),
            (-1, 56),
            (-1, 61),
            (1, 69),
            (-1, 73),
            (1, 76),
            (-1, 81),
            (1, 83),
            (-1, 95),
            (1, 98),
            (-1, 100),
            (1, 103),
        ]
    ):
        if abs(z - center) > 33 or k in skip:
            continue
        mood = ["smile", "grin", "pleased", "ooh", "smug", "side"][k % 6]
        a = sin(t * 3 + k * 4.2)
        b = sin(t * 2.1 + k * 0.83)
        up = k % 3 == 0
        arms = [(-7 + a * 3, 0, -6), (-37 - b * 5, 9, 17)]
        if up:
            arms[1] = (-143 + a * 16 - 7 * excite, 17, s * 22 + b * 13)
        if k % 5 == 1:
            arms[0] = (-88 + 4 * b, 15, -9)
        x = s * (10.11 + 0.35 * (k % 3))
        yaw = -s * (64 + 23 * (k % 2))
        r = actor(
            w.root,
            k % 20,
            x,
            0.156,
            z,
            yaw,
            t=t,
            phase=k + 2,
            body=(2.7 * a, -4 * b, 2 * b),
            mood=mood if excite < 0.6 else ("ooh" if k % 2 else "grin"),
            head=(4 * b, 9 * a, 5 * b),
            arms=arms,
            scale=0.99 if k % 4 else 0.914,
        )
        if k % 5 == 1:
            p = w.root.at(*r["hand"][0].pos(), ry=yaw, rx=4, rz=-6 + b * 4)
            p.box(0, 0.539, 0.256, 0.586, 1.021, 0.121, OCEAN, "plastic", r=0.06)
            p.box(0, 0.54, 0.331, 0.535, 0.919, 0.047, "557dd4", "glass", r=0.018)
            p.cyl(-0.122, 0.876, 0.375, 0.145, 0.063, DK, "plastic", rx=90, k="stick")


def runner(
    n,
    name,
    f,
    x,
    y,
    z,
    yaw=0,
    *,
    distance=0,
    rate=1,
    lean=19,
    turn=0,
    mood="smug",
    pitch=0,
    roll=0,
    pose=0,
    arm=1,
    look=0,
    hat=(0.0, 0.0),
    scale=1,
    blink=False,
):
    h, body, head, arms, legs = running_pose(distance, rate, lean, turn, pitch, roll, pose, arm, look)
    return actor(
        n,
        name,
        x,
        y + h * scale,
        z,
        yaw,
        t=f / 30,
        scale=scale,
        body=body,
        head=head,
        mood=mood,
        arms=arms,
        legs=legs,
        blink=blink,
        hat_motion=hat,
    )


def running_pose(distance, rate=1, lean=19, turn=0, pitch=0, roll=0, pose=0, arm=1, look=0):
    """Distance-driven run cycle, also used by the composable performance tracks."""
    a = distance * pi / 5.73 + pose
    step = sin(a)
    wave = cos(a)
    alpha = rate * step
    arms = [(-lean * 0.4 + s * alpha * 62 * arm, s * (-3 + 14 * step), s * (7 + 3 * wave)) for s in (-1, 1)]
    legs = [(-s * alpha * 52, s * 3, s * 2) for s in (-1, 1)]
    h = 0.06 + 0.075 * abs(alpha) + 0.146 * alpha**2
    body = (lean + 2.7 * abs(alpha), turn + 9 * step, roll + 3.1 * step)
    head = (-lean * 0.88 + pitch, look - turn - 7.5 * step, -roll - 0.95 * step)
    return h, body, head, arms, legs


def chips(n, point, frame, color=ICEBLUE, r=1, seed=4, count=18):
    """Emit a small trail of hard-edged confetti from a single contact."""
    rng = random.Random(seed)
    for j in range(count):
        u = (frame - rng.uniform(-0.6, 1.5)) / rng.uniform(7.0, 16.0)
        a = j * 2.4
        h = rng.uniform(0.39, 2.98) * r
        d = rng.uniform(0.84, 3.262) * r
        size = r * rng.uniform(0.062, 0.194) * (1 - u)
        if 0 < u < 1:
            x, y, z = point
            n.box(
                x + d * u * cos(a),
                y + 4 * u * (1 - u) * h,
                z + d * u * sin(a),
                size,
                size * 0.53,
                size * 1.4,
                [color, "fff7bd", color, "fece33"][j % 4],
                "lit",
                rx=u * 321,
                ry=j * 234 + u * 177,
                rz=u * 429,
                r=0.009,
            )


def gust(n, x, y, z, f, *, direction=0, amt=1, col=ICEBLUE, travel=1, scale=1):
    """Thin tapered light streaks attached behind a running silhouette."""
    if amt <= 0.0:
        return
    q = n.at(x, y, z, ry=direction, s=scale)
    rng = random.Random(4040)
    for j in range(23):
        a = 2.4 * j
        u = rng.random()
        k = (u + f * (0.051 + 0.048 * rng.random())) % 1
        radius = 1.48 + 0.85 * rng.random()
        left = (radius + 0.54 * k) * cos(a)
        h = 2.64 + (radius + 0.28 * k) * sin(a)
        length = (0.91 + rng.random() * 3.836) * amt * travel
        sz = (0.026 + rng.random() * 0.056) * amt * (1 - k * 0.63)
        b = -0.94 - k * 5.68 * travel
        q.line(
            (left, h, b),
            (left * 1.11, h + sin(a) * 0.25, b - length),
            sz,
            [col, "fff6c1", col, "f2fcff"][j % 4],
            "lit",
            k="box",
            depth=sz * 0.53,
        )


def shift(w, x=0, y=0, z=0):
    d = v(x, y, z)
    w.eye = v(*w.eye) + d
    w.aim = v(*w.aim) + d
