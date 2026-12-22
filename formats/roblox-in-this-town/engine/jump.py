"""You or AI? · The playtest. Frame numbers are absolute at 30 fps."""

from functools import lru_cache
from math import sin, cos, tan, radians
import random

from stage import World, Node, v, I, clamp, sm, pulse, pop, mix, tint, tiles
from cast import actor, CREAM, GOLD, DK
from art import icon, FONTS, Image, ImageDraw, ImageFont
from props import word
from plaza import hall, tree, streetlamp, shop

from projector import look

# The mayor's two-word challenge becomes a succession of playtests. Offsets
# are tied to the same words as the captions, independent of voice speed.
ENTER, FAIL, CITY, RETRY, FIX, OUT = 404, 425, 454, 480, 522, 563
LOAD = 409
LIFT = CITY - 3
THUD = min(RETRY - 7, max(CITY + 19, 469 + 2))
FLY = max(RETRY + 9, min(FIX - 17, 503 - 4))
BOOT = FIX - 9
FIRE = min(OUT - 18, 536 - 3)
DOCK = min(OUT - 11, FIRE + 8)
TEST_HEIGHT = 4.68
SEA = -0.37
ICE, CYAN, NAV = "d8f6ff", "14dcff", "142444"


@lru_cache(None)
def surroundings():
    """The virtual version of the plaza omits the physical projector and crowd."""
    w = World()
    n = w.root.at(0, SEA, 0)
    rng = random.Random(938)
    n.box(0, -0.46, 0, 180, 0.72, 210, "77c55c", "leaf", r=0)
    n.box(0, -0.21, 0, 48, 0.26, 58, "817071", "road", r=0)
    for col in range(-4, 5):
        for row in range(-8, 4):
            n.box(
                col * 3.4,
                -0.115,
                row * 3.4,
                3.376,
                0.23,
                3.376,
                rng.choice(("e8cfae", "e6c6a9", "ebd6bc", "e2c5a6")),
                "stone",
            )
    # A strip of water between the plaza and the hills makes the air
    # underneath City Hall obvious at a glance.
    n.box(0, -0.11, -47, 123, 0.13, 39, "429fd9", "plastic", r=0)
    for side in (-1, 1):
        for z, sz in ((-24, 0.73), (-13, 0.62), (-7, 0.47)):
            tree(n, 11.3 * side, z, sz, (z + side) % 4)
        shop(
            n.at(18.9 * side, 0, -23, ry=-18 * side, s=0.72),
            (
                "BOOKS" if side > 0 else "MARKET",
                "6fc2b8" if side > 0 else "f3b145",
                "387670" if side > 0 else "963244",
                "e35d41",
            ),
            28,
        )
        for z in (-11.6, -5.7):
            streetlamp(n.at(7.6 * side, 0, z, s=0.62))
            n.box(9.89 * side, 0.36, z, 2.77, 0.72, 3.31, "d3af94", "stone", r=0.06)
            for k in range(8):
                n.ball(
                    (9.89 + rng.uniform(-1.07, 1.07)) * side,
                    1.0,
                    z + rng.uniform(-1.3, 1.3),
                    1.65,
                    1.93,
                    1.58,
                    tint("58ad41", rng.uniform(0.83, 1.2)),
                    "leaf",
                    detail="clump",
                )
    for j in range(13):
        n.ball(
            (j - 6) * 11,
            -9,
            -62 + rng.uniform(-6, 6),
            25,
            rng.uniform(17, 29),
            26,
            rng.choice(("6eb670", "5aaf69", "78ba60")),
            "leaf",
            detail="clump",
            ry=j * 7,
        )
    for x, y, size in ((-53, 21, 1.24), (-24, 43, 0.86), (2, 81, 0.78), (27, 29, 1.12), (61, 56, 1.36)):
        cloud = n.at(x=x, y=y, z=-89, s=size)
        for dx, dy, d in ((-8, -1, 8), (-4, 0.85, 9), (1, 3, 12), (7, 0.5, 9), (11, -1, 6)):
            cloud.ball(dx, dy, rng.uniform(-1, 1), d + 2, d * 0.8, d, "fffdf6", "lit", detail="rock")
    return w.finish()


@lru_cache(None)
def building():
    w = World()
    n = w.root
    hall(n)
    # A physical sign large enough to read when the entire building takes off.
    n.box(0, 14.58, 4.77, 13.4, 2.97, 0.41, NAV, "metal", r=0.10)
    n.box(0, 14.58, 5.01, 13.18, 2.75, 0.10, GOLD, "metal", r=0.045)
    n.box(0, 14.58, 5.09, 12.95, 2.49, 0.08, "203059", "cloth", r=0.033)
    word(n, 0, 14.58, 5.151, 12.54, 2.25, "CITY HALL", "fff8da", pad=0.035)
    n.box(0, -0.445, -2.61, 36.16, 0.901, 15.1, "875c45", "stone", r=0.07)
    n.box(0, -0.024, -2.61, 36.42, 0.34, 15.4, "c59473", "stone", r=0.07)
    for i in range(-5, 6):
        n.box(i * 3.04, -0.96, -2.6, 0.69, 0.32, 13.22, "533624", "wood", r=0.02)
    return w.finish()


@lru_cache(None)
def trousers():
    """The same blue jeans, with white socks visible once out of the shoes."""
    w = World()
    n = w.root
    n.box(0, -0.585, 0, 0.993, 1.17, 0.996, "273859", "cloth", r=0.026)
    n.box(0, -1.126, 0, 1.004, 0.17, 1.011, "1e2947", "cloth")
    n.box(0, -0.75, 0.501, 0.861, 0.495, 0.054, "203251", "cloth", r=0.022)
    n.box(0, -0.62, 0.538, 0.692, 0.055, 0.034, "455379", "cloth", rz=3)
    n.box(0, -1.443, 0, 0.835, 0.61, 0.848, "fff5db", "cloth", r=0.055)
    n.box(0, -1.64, 0.073, 0.846, 0.301, 1.005, "fff5db", "cloth", r=0.078)
    n.box(0, -1.306, 0, 0.846, 0.078, 0.86, "1188d7", "cloth", r=0.008)
    n.box(0, -1.438, 0, 0.847, 0.057, 0.86, "1188d7", "cloth", r=0.008)
    return w.finish()


@lru_cache(None)
def sneaker():
    w = World()
    n = w.root
    n.box(0, 0.077, 0.185, 1.138, 0.153, 1.554, DK, "plastic", r=0.052)
    n.box(0, 0.203, 0.171, 1.17, 0.155, 1.534, CREAM, "plastic", r=0.057)
    n.box(0, 0.353, 0.4, 1.115, 0.314, 1.055, "f58d0f", "plastic", r=0.096)
    n.box(0, 0.495, 0.64, 1.068, 0.217, 0.593, "ffb119", "plastic", r=0.088)
    for x in (-1, 1):
        n.box(0.491 * x, 0.434, -0.063, 0.152, 0.592, 1.073, "f17814", "plastic", r=0.045)
        n.box(0.482 * x, 0.723, -0.047, 0.18, 0.133, 1.081, "252f49", "cloth", r=0.044)
        n.box(0.568 * x, 0.419, -0.054, 0.043, 0.305, 0.766, "ffd744", "plastic", rz=4 * x, r=0.019)
        n.tile(0.592 * x, 0.423, -0.041, 0.44, 0.279, icon("bolt", NAV), ry=90 * x)
    n.box(0, 0.474, -0.537, 1.001, 0.577, 0.178, "ffb716", "plastic", r=0.04)
    n.box(0, 0.716, -0.523, 1.0, 0.139, 0.165, "252f49", "cloth", r=0.038)
    n.box(0, 0.31, -0.151, 0.96, 0.167, 0.881, DK, "cloth", r=0.025)
    n.box(0, 0.632, 0.443, 0.993, 0.447, 0.174, "e96a0d", "cloth", rx=-17, r=0.052)
    n.box(0, 0.607, 0.567, 0.674, 0.421, 0.123, "253861", "cloth", rx=-31, r=0.057)
    for j in range(3):
        n.box(
            0,
            0.566 + j * 0.089,
            0.703 - j * 0.049,
            0.569,
            0.055,
            0.07,
            "fff1cd",
            "cloth",
            rx=-31,
            rz=4 * (1 - 2 * (j % 2)),
            r=0.016,
        )
    return w.finish()


def puff(n, i, hit, span, x, y, z, wide, count, scale):
    """Expanding 3D dust, seeded by the impact rather than the current frame."""
    if not hit <= i < hit + span:
        return
    rng = random.Random(hit)
    for j in range(count):
        u = clamp((i - hit - rng.uniform(0, span * 0.16)) / (span * rng.uniform(0.66, 0.84)))
        side = (-1, 1)[j % 2]
        dist = wide * (rng.uniform(0.23, 1.0) + u * 0.36)
        h = scale * 4 * u * (1 - u)
        width = h * rng.uniform(0.41, 1.0)
        n.ball(
            x + dist * side,
            y + h * rng.uniform(0.17, 0.65),
            z + rng.uniform(-0.24, 0.24),
            width * 1.41,
            width * 0.93,
            width,
            rng.choice(("fdf2d2", "fffcee", "f5c995")),
            "plain",
            detail="rock",
            rz=u * 97,
        )


def jump_building(w, i):
    n = w.root
    h = clamp((i - LIFT) / (THUD - LIFT))
    arc = 4 * h * (1 - h)
    up = 9.72 * arc
    preload = pulse(i, LIFT - 7, LIFT, LIFT + 5)
    squash = pulse(i, THUD - 1, THUD + 1, THUD + 7)
    bounce = pulse(i, THUD + 2, THUD + 6, THUD + 10)
    z = -22.25
    n.at(
        0.61 * arc,
        SEA + up + 0.37 * bounce,
        z,
        rx=-2.6 * arc,
        rz=arc * 5.47 * (1.55 - 2 * h),
        s=(0.467 + 0.053 * preload + 0.043 * squash, 0.467 - 0.080 * preload - 0.065 * squash, 0.467),
    ).paste(building())
    puff(n, i, LIFT, 15, 0, SEA, z + 2.35, 8.7, 23, 1.64)
    puff(n, i, THUD, 13, 0, SEA, z + 3.06, 9.1, 26, 2.15)
    if 0 < h < 0.79:
        for j in range(15):
            u = h * 1.4 + (j % 5) * 0.021
            y = SEA + arc * (1 - u) * (2.5 + 0.47 * (j % 7)) - 0.27
            width = 0.31 + 0.12 * sin(j * 13.7)
            n.box(
                (j - 7) * 1.12,
                y,
                -20 + 0.42 * sin(j * 1.86),
                width,
                width * 0.82,
                width,
                ("b37041", "cfa674", "cf8054")[j % 3],
                "stone",
                rx=j * 31 + h * 318,
                rz=210 * h,
            )


def pad(n, i):
    n.cyl(0, -0.296, 0, 5.286, 0.177, DK, "metal")
    n.cyl(0, -0.185, 0, 5.051, 0.109, CYAN, "glow")
    n.cyl(0, -0.077, 0, 4.97, 0.152, "193357", "metal")
    n.hoop(0, -0.106, 0, 2.236, CYAN, "glow", rx=90, k="wire")
    charge = (
        pulse(i, LOAD - 4, LOAD + 2, LOAD + 7)
        + pulse(i, FLY - 8, FLY, FLY + 7)
        + pulse(i, FIRE - 4, FIRE + 1, FIRE + 7)
    )
    for j in range(16):
        k = n.at(ry=22.5 * j)
        k.box(0, 0.015, 2.204, 0.596, 0.039, 0.127, "fff7bd" if charge > 0.5 else GOLD, "lit", r=0.014)
    if charge > 0:
        n.light(0, 0.53, 0.73, "59f4ff", 3.3, charge * 0.72)


def pose(w, i):
    n = w.root
    scan = pulse(i, LOAD, FAIL, FAIL + 9)
    flat = pop(i, FAIL - 1, FAIL + 6, 0.94) * (1 - sm(i, LIFT, LIFT + 3))
    shock = pop(i, LIFT + 3, LIFT + 9, 0.84) * (1 - sm(i, THUD, THUD + 7))
    thud = pulse(i, THUD - 1, THUD + 2, THUD + 8)
    lean = pulse(i, FLY - 10, FLY - 2, FLY + 2)
    high = sm(i, FLY - 1, FLY + 8)
    align = sm(i, FIRE - 1, DOCK + 1)
    look_down = sm(i, FLY + 3, FLY + 9) * (1 - sm(i, DOCK - 3, DOCK + 4))
    spring = sm(i, DOCK, DOCK + 5)
    # The first ballistic arc ends in mid-air at the shoes' contact point.
    u = clamp((i - FLY) / (DOCK - FLY))
    h = TEST_HEIGHT * (1 - (1 - u / 0.647) ** 2)
    launch = clamp((i - DOCK - 1) / (OUT - DOCK - 2))
    h += 17.83 * (launch**1.72)
    mood = (
        "proud"
        if i < FAIL
        else "huh"
        if i < FAIL + 6
        else "deadpan"
        if i < LIFT + 4
        else "gasp"
        if i < THUD + 1
        else "grump"
        if i < FLY + 5
        else "sweat"
        if i <= DOCK
        else "grin"
    )
    tilt = 6 * scan + 7 * flat - 17 * shock + 8 * thud + 8 * lean + 21 * look_down + 31 * spring
    roll = -3 + 8 * flat - 6 * shock + thud * 4 + 10 * high - 13 * align
    head = (tilt, 2 - 11 * scan + 8 * flat + 14 * shock - 9 * look_down, roll)
    body = (
        1 + 6 * scan - 5 * flat - 4 * shock + 10 * thud + 19 * lean - 8 * high + 9 * look_down - 3 * spring,
        4 - 2 * flat - 4 * shock - 8 * look_down,
        -2 * flat + 4 * shock + 5 * look_down - 6 * spring,
    )
    arms = []
    legs = []
    swing = high * (1 - align)
    for side in (-1, 1):
        arms.append(
            (
                -9
                + scan * 15
                - 62 * shock
                + 27 * lean
                - 72 * high
                - (14 + 44 * side) * swing
                + (63 if side < 0 else -91) * spring,
                -side * (6 + 18 * shock + 6 * swing),
                side
                * (
                    4
                    + 2 * scan
                    + 3 * flat
                    + 24 * shock
                    + 4 * lean
                    + 22 * high
                    - (19 if side < 0 else 18) * spring
                ),
            )
        )
        legs.append(
            (
                (-8 + side * 22) * swing + side * 12 * spring,
                side * (3 + 11 * swing),
                side * (4 + 9 * swing + 4 * spring),
            )
        )
    # Compression about the soles keeps the planted shoes absolutely still.
    p = n.at(y=h, s=(1 + 0.024 * lean, 1 - 0.10 * lean - 0.044 * thud, 1))
    a = actor(
        p,
        "hero",
        t=(i - ENTER) / 30,
        head=head,
        body=body,
        arms=arms,
        legs=legs,
        mood=mood,
        blink=THUD <= i < THUD + 2 or FLY - 3 <= i < FLY - 1,
        legwear=trousers(),
    )
    for k, side in enumerate((-1, 1)):
        j = FIRE + k
        u = clamp((i - j) / (DOCK - FIRE))
        take = u * u
        start = n.at(0.643 * side, 0, 0.001, ry=side * 6)
        end = a["legs"][k].at(0, -2.0, 0)
        # Spread on entry so the viewer sees both incoming shoes around
        # the word "shoes" before they latch onto the socks.
        arc = 4 * u * (1 - u)
        foot = Node(w, mix(start.m, end.m, take)).at(side * 1.10 * arc, 0, 0.083 * arc, rz=side * 19 * arc)
        foot.paste(sneaker())
        foot.mark("Boot", (0, 0.39, 0.19), 0.76, "prop")
        charge = pulse(i, j - 6, j + 2, DOCK + 3)
        if charge > 0:
            foot.box(
                0,
                0.184,
                0.954,
                0.923 * sm(charge, 0, 0.81),
                0.08,
                0.063,
                (0.92 * charge, 0.72 + 0.26 * charge, 1.0),
                "glow",
            )
        if i > j:
            trail = min(foot.pos()[1], 3.54 + 0.225 * sin(0.89 * i + side))
            for z, c, r in ((-0.168, CYAN, 0.68), (0.009, "fffcc3", 0.37)):
                foot.draw("cone", 0, -trail * 0.5, z, r, trail, r, c, "glow", rz=180)
            foot.cyl(0, -0.013, 0.079, 0.52, 0.049, ICE, "glow")
            foot.light(0, -0.432, 0.139, "3dcaff", 1.8, 1.25)
        if DOCK + k <= i < DOCK + k + 9:
            ringphase = (i - DOCK - k) / 9
            for q in range(6):
                qn = foot.at(ry=q * 60.0 + 20.0)
                qn.box(
                    0,
                    0.251 + 0.324 * ringphase,
                    0.41 + 1.5 * ringphase,
                    0.098,
                    0.12,
                    0.71 * (1 - ringphase),
                    "fff1a7" if q % 2 else "b2f8ff",
                    "glow",
                    rx=-13.0,
                )
    puff(n, i, FLY, 13, 0, 0.062, 0.28, 1.214, 12, 0.618)
    puff(n, i, FIRE, 12, 0, 0.074, 0.28, 1.214, 12, 0.64)


def camera(w, i):
    if i < FAIL:
        w.scene = "Add jumping"
        w.dolly(
            (i - ENTER) / (FAIL - ENTER),
            (2.21, 5.52, 6.69, 0.035, 3.72, 0, 46, 3.1),
            (-1.43, 4.9, 10.42, 0.05, 3.41, 0, 51.9, -1.82),
        )
    elif i < RETRY:
        w.scene = "No movement" if i < LIFT else "City Hall jumps"
        close = sm(i, FAIL, FAIL + 5)
        retract = sm(i, max(FAIL + 6, LIFT - 13), LIFT + 2)
        w.dolly(
            retract,
            (1.157 - 0.39 * close, 4.953, 6.238 - 0.894 * close, 0.031, 4.195, 0, 43.4, -2.2 + close * 4.68),
            (-0.926, 5.86, 12.031, 0.0, 4.993, 0, 58.4, 0.849),
            0.0,
        )
        track = pulse(i, LIFT - 3, (LIFT + THUD) / 2, THUD + 2)
        crush = pulse(i, THUD - 1, THUD + 1, THUD + 6)
        w.aim = v(*w.aim) + v(0.142 * track, 0.64 * track - 0.45 * crush, 0)
        w.eye = v(*w.eye) + v(0.445 * track, -0.24 * track, 0.527 * track)
        w.roll += track * 1.53 - 2.66 * crush
        k = i - THUD
        if k >= 0:
            w.eye += v(0.18 * sin(2.7 * k), 0.275 * cos(1.81 * k), 0) * (0.68**k)
    elif i < BOOT:
        w.scene = "Just the player"
        w.dolly(
            (i - RETRY) / (FLY - RETRY),
            (-2.952, 3.332, 8.482, 0.007, 3.043, 0, 53.42, -3.22),
            (-1.669, 4.061, 10.033, 0.036, 3.663, 0.05, 51.044, 0.446),
        )
        up = sm(i, FLY - 3, FLY + 7)
        w.eye = v(*w.eye) + v(0.54 * up, 0.54 * up, 2.26 * up)
        w.aim = v(*w.aim) + v(0.09 * up, 0.974 * up, 0)
        w.fov += 6.0 * up
        w.roll += 2.176 * up
    elif i < FIRE:
        w.scene = "Empty sneakers"
        w.dolly(
            (i - BOOT) / (FIRE - BOOT),
            (1.91, 3.963, 6.826, 0.0, 0.593, 0.14, 47.21, 3.12),
            (-0.979, 3.844, 6.313, 0.0, 0.561, 0.14, 45.21, -1.239),
        )
        w.fov -= 4.36 * pulse(i, BOOT, BOOT + 3, BOOT + 9)
    else:
        w.scene = "Shoes catch up"
        u = sm(i, FIRE, DOCK + 2)
        w.dolly(
            u,
            (2.43, 3.442, 12.194, 0.047, 4.943, 0.0, 55.69, -2.437),
            (0.933, 3.138, 10.572, 0.0, 4.907, 0.0, 57.46, 1.924),
            0,
        )
        up = sm(i, DOCK + 1, OUT)
        hit = pulse(i, DOCK - 1, DOCK + 2, DOCK + 6)
        w.eye = v(*w.eye) + v(-up, 0.315 * hit + 1.123 * up, 0.605 * up)
        w.aim = v(*w.aim) + v(0, 3.335 * up - 0.145 * hit, 0)
        w.roll += 1.098 * hit - 5.217 * up


@lru_cache(None)
def tag_art(test):
    im = Image.new("RGBA", (783, 194))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((3, 4, 779, 191), radius=61, fill="#111d35", outline="#eafaff", width=11)
    d.ellipse((50, 64, 114, 128), fill="#35ece9")
    d.text(
        (426, 89),
        f"TEST 0{test}",
        font=ImageFont.truetype(str(FONTS / "Barlow-ExtraBold.ttf"), 137),
        anchor="mm",
        fill="#ffffff",
    )
    return tiles.set(f"playtest-{test}", im)


def test_tag(w, i):
    phase = 1 if i < RETRY else 2 if i < FIRE else 3
    # A small pin in the test viewport. Keep it upright during the impacts.
    basis = look(w.eye, w.aim, roll=w.roll)
    a = I.copy()
    a[:3, :3] = basis[:3, :3].T
    a[:3, 3] = v(*w.eye)
    h = 2.0 * tan(radians(w.fov / 2))
    ww = h * 9 / 16
    size = 0.253 * ww
    Node(w, a).tile(
        -0.318 * ww,
        (0.382 + 0.164 * sm(i, DOCK + 1, DOCK + 6)) * h,
        -1,
        size,
        size * 194 / 783,
        tag_art(phase),
        "panel",
    )


def frame(i):
    w = World()
    w.extend(surroundings())
    w.shadow = (0, 4, -8, 49)
    w.sun = (-0.46, 0.86, 0.54)
    w.hue = "sun"
    jump_building(w, i)
    pad(w.root, i)
    pose(w, i)
    camera(w, i)
    if i < DOCK + 6:
        test_tag(w, i)
    return w
