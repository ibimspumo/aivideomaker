from cast import *

FROST = "e6f4fb"
INKBLUE = "142038"
CHARCOAL = "242637"
TEAL = "2cceee"
YOLK = "ffb32a"
PINK = "fb3a56"
PURPLE = "9167e9"


def word(
    n,
    x,
    y,
    z,
    w,
    h,
    words,
    fg="ffffff",
    bg="",
    ry=0,
    rx=0,
    rz=0,
    font="Barlow-ExtraBold.ttf",
    mat="panel",
    pad=0.06,
):
    n.tile(x, y, z, w, h, label(words, fg, bg, w / h, font, pad), mat, rx, ry, rz)


def board(n, x, y, z, wide, tall, words, bg="234292", fg="ffeb8a", frame="162549", th=0.115):
    n.box(x, y, z, wide, tall, 0.236, frame, "plastic", r=0.051)
    n.box(x, y, z + 0.13, wide - th * 2, tall - th * 2, 0.058, bg, "plastic", r=0.025)
    word(n, x, y, z + 0.165, wide - 0.47, tall - 0.45, words, fg, pad=0.02)


def plant(n, x, y, z, s=1, color="c66337", tip="6ec445", name=0):
    u = n.at(x, y, z, s=s)
    u.cyl(0, 0.499, 0, 1.15, 0.998, color, "stone", k="pot")
    u.cyl(0, 0.942, 0, 1.24, 0.211, tint(color, 1.08), "stone")
    u.cyl(0, 1.056, 0, 1.098, 0.041, "4f392e", "stone")
    for i in range(9):
        k = u.at(ry=i * 133.2 + name)
        ang = 22 + 24 * (0.5 + 0.5 * cos(i * 24))
        k = k.at(0, 1, 0, rx=ang)
        k.ball(
            0,
            0.63 + (0.16 * sin(i * 1.35)),
            0,
            0.51,
            1.517 + i % 4 * 0.09,
            0.207,
            tint(tip, 0.7 + 0.32 * (i / 8)),
            "leaf",
            detail="rock",
        )
    u.ball(0, 2.067, 0, 0.4, 2.367, 0.293, tip, "leaf", detail="rock", rx=-7)


def potlight(n, x, y, z, col):
    n.cyl(x, y - 0.05, z, 0.647, 0.1, "30324a", "metal")
    n.cyl(x, y - 0.09, z, 0.546, 0.069, col, "glow")


def paperback(n, x, y, z, col, width=1.38, d=1.01, tilt=0):
    q = n.at(x, y, z, ry=tilt)
    q.box(0, 0, 0, width, 0.219, d, col, "cloth", r=0.015)
    q.box(0, 0, 0.036, width - 0.063, 0.151, d - 0.005, "fff1d2", "plain")


def books(n, x, y, z, count=8, seed=5):
    rng = random.Random(seed)
    colors = ["ec5c38", "e8ae30", "7eb87d", "3d7192", "302f50", "ff8796", "86c6b5", "b64a3c"]
    p = x
    for j in range(count):
        w = rng.uniform(0.14, 0.322)
        h = rng.uniform(0.844, 1.408)
        c = rng.choice(colors)
        n.box(p + w / 2, y + h / 2, z, w, h, 0.798, c, "cloth")
        n.box(p + w / 2, y + h * 0.771, z + 0.4, w * 0.74, 0.099, 0.009, CREAM)
        n.box(p + w / 2, y + h * 0.16, z + 0.4, w * 0.77, 0.034, 0.014, tint(c, 0.73))
        p += w + 0.006


def clock(n, x, y, z, r, hr=8, minute=0):
    p = n.at(x, y, z, s=r)
    p.cyl(0, 0, 0, 2.10, 0.128, INKBLUE, "metal", rx=90)
    p.cyl(0, 0, 0.062, 1.926, 0.053, "fff6dd", "plastic", rx=90)
    for i in range(12):
        q = p.at(rz=-i * 30)
        q.box(0, 0.792, 0.102, 0.069 if i % 3 == 0 else 0.03, 0.188, 0.021, INKBLUE)
    for j, (ln, a, col) in enumerate(
        [(0.53, hr * 30 + minute * 0.5, INKBLUE), (0.691, minute * 6, "d12e28")]
    ):
        q = p.at(rz=-a)
        q.box(0, ln * 0.46, 0.13 + j * 0.021, 0.081 - j * 0.027, ln, 0.021, col)
    p.cyl(0, 0, 0.159, 0.185, 0.092, INKBLUE, rx=90, k="stick")


def chair(n, x=0, z=0, color="097ef4", height=1.32, office=True):
    q = n.at(x, 0, z)
    if office:
        q.cyl(0, height * 0.435, 0, 0.32, height * 0.77, "282d42", "metal")
        for i in range(5):
            leg = q.at(ry=i * 72)
            leg.box(0, 0.284, 0.584, 0.174, 0.181, 1.28, "2d3554", "metal", rx=8, r=0.046)
            leg.cyl(0, 0.127, 1.144, 0.277, 0.162, DK, "plastic", rz=90, k="stick")
    else:
        for i in [-1, 1]:
            for j in [-1, 1]:
                q.box(i * 0.84, height * 0.45, j * 0.79, 0.133, height * 0.9, 0.136, DK, "metal")
    q.box(0, height - 0.175, 0.028, 2.38, 0.35, 1.95, DK, "cloth", r=0.141)
    q.box(0, height - 0.059, 0.04, 2.32, 0.132, 1.89, color, "cloth", r=0.058)
    q.box(0, height + 1.356, -0.838, 2.456, 3.051, 0.514, DK, "plastic", rx=-4, r=0.156)
    q.box(0, height + 1.55, -0.677, 2.34, 2.963, 0.293, color, "cloth", rx=-4, r=0.128)
    if not office:
        return
    q.box(0, height + 2.932, -0.966, 2.219, 1.02, 0.428, color, "cloth", rx=-4, r=0.147)
    q.box(0, height + 2.888, -0.768, 1.822, 0.673, 0.367, DK, "cloth", r=0.135)
    q.tile(0, height + 2.538, -1.207, 0.633, 0.642, icon("bolt", "f8ca4e"), ry=180)
    for i in [-1, 1]:
        q.box(
            i * 1.111,
            height + 1.714,
            -0.651,
            0.27,
            2.93,
            0.498,
            tint(color, 0.73),
            "cloth",
            rz=-3 * i,
            r=0.099,
        )
        q.box(i * 0.847, height + 1.676, -1.103, 0.089, 2.461, 0.079, color, "plastic", rx=-4, r=0.03)


def mouse(n, x=1.343, y=2.753, z=1.685, col="161e36", accent="2ed8ff", press=0):
    m = n.at(x, y, z, rx=press * 4)
    m.box(0, 0.058, 0, 0.482, 0.12, 0.765, accent, "lit", r=0.059)
    m.ball(0, 0.109, 0, 0.53, 0.344, 0.832, col, "plastic")
    for j in [-1, 1]:
        m.box(
            j * 0.116,
            0.217 - 0.023 * (j == 1) * press,
            0.156,
            0.208,
            0.084,
            0.359,
            tint(col, 1.26),
            "plastic",
            rx=8,
            r=0.042,
        )
    m.cyl(0, 0.261, 0.227, 0.157, 0.058, accent, "lit", rz=90, k="stick")
    m.box(0, 0.268, -0.151, 0.053, 0.024, 0.141, accent, "lit", rx=-14)


def keyboard(n, x=-0.416, y=2.767, z=1.71, mini=False, color="20243c", accent="22e0ff"):
    q = n.at(x, y, z)
    q.box(0, 0, 0, 2.476, 0.151, 0.992, color, "metal", r=0.044)
    q.box(0, -0.013, -0.492, 2.413, 0.022, 0.021, accent, "lit", r=0.006)
    if mini:
        for j in range(3):
            q.box(0, 0.075, 0.29 * (j - 1), 2.245, 0.057, 0.161, "636c83", r=0)
        return
    for j in range(5):
        for i in range(13):
            if j == 0 and 3 <= i <= 8:
                continue
            c = "343e5c" if (i + j) % 3 else "495771"
            if (i, j) in [(2, 2), (3, 3), (3, 2), (4, 2), (0, 4), (12, 2)]:
                c = accent
            q.box((i - 6) * 0.18, 0.098, (j - 2) * 0.176, 0.153, 0.083, 0.153, c, "plastic", r=0.014)
    q.box(-0.09, 0.098, -0.352, 1.05, 0.084, 0.153, "788ca4", "plastic", r=0.015)


def monitor(
    n,
    x=0,
    y=4.62,
    z=3.641,
    w=5.28,
    mode="live",
    compact=False,
    ry=180,
    base=2.68,
    accent="29d9ff",
    title=False,
):
    """Screen lies in the XY plane. The seated actor looks toward positive Z."""
    h = w * 9 / 16
    n.box(x, (y + base) / 2, z + 0.21, 0.286, y - base, 0.257, INKBLUE, "metal", r=0.033)
    n.box(x, base + 0.051, z + 0.02, w * 0.39, 0.117, 0.867, CHARCOAL, "metal", r=0.051)
    q = n.at(x, y, z, ry=ry)
    q.box(0, 0, -0.107, w + 0.188, h + 0.212, 0.226, "101426", "plastic", r=0.047)
    q.box(0, 0.007, -0.234, w * 0.671, h * 0.73, 0.158, "1e2940", "plastic", r=0.059)
    q.box(0, -h / 2 - 0.022, 0.003, w + 0.164, 0.207, 0.053, "202842", "metal", r=0.014)
    q.box(0, -h / 2 - 0.033, 0.033, w * 0.29, 0.034, 0.011, accent, "lit", r=0.004)
    q.cyl(w * 0.449, -h / 2 - 0.041, 0.039, 0.037, 0.026, "a8ff63", "glow", rx=90, k="stick")
    if mode == "live":
        q.tile(0, 0.027, 0.039, w, h, 0, "screen")
        if title:
            q.tile(0, 0.85, 0.047, w * 0.721, w * 0.1382, brand(), "panel")
    elif mode == "brand":
        q.box(0, 0, 0.018, w, 0.018 + h, 0.016, "94dcf4", "lit", r=0.003)
        q.tile(0, 0.027, 0.049, w * 0.952, w * 0.182, brand(), "panel")
    if not compact:
        for s in [-1, 1]:
            q.box(s * w * 0.448, 0, -0.24, 0.056, h * 0.811, 0.051, accent, "lit", r=0.024)
            q.box(s * w * 0.269, 0, -0.322, 0.051, h * 0.49, 0.04, "3d5067", "metal", rz=-34 * s, r=0.015)
        q.tile(0, 0, -0.326, 0.663, 0.676, icon("bolt", accent), "panel", ry=180)
    return q


def computer(n, mode="live", show=True, accent="32dfff", title=False):
    # Standard seated human. Table surfaces, control caps and mouse are all separate geometry.
    for i in (-1, 1):
        for z in [1.32, 4.17]:
            n.box(i * 3.958, 1.255, z, 0.252, 2.507, 0.26, "292740", "metal", r=0.04)
        n.box(i * 3.96, 0.28, 2.745, 0.179, 0.182, 2.698, "454559", "metal")
    n.box(0, 2.568, 3.513, 8.782, 0.244, 4.91, "c2834b", "oak", r=0.038)
    n.box(0, 2.531, 1.056, 8.68, 0.04, 0.021, "ffbc69", "wood")
    n.box(0, 2.706, 1.847, 4.74, 0.026, 1.469, accent, "lit", r=0.011)
    n.box(0, 2.725, 1.847, 4.691, 0.021, 1.4, "1f294d", "cloth", r=0.01)
    keyboard(n)
    mouse(n)
    if show:
        monitor(n, z=5.121, mode=mode, accent=accent, title=title)
        for s in [-1, 1]:
            a = n.at(s * 2.995, 2.7, 3.35, ry=180 + s * -12)
            a.box(0, 0.583, 0, 0.52, 1.15, 0.563, "191c30", "plastic", r=0.067)
            for j in range(2):
                a.cyl(0, 0.355 + 0.51 * j, 0.276, 0.425, 0.08, "373c52", "plastic", rx=90)
                a.cyl(0, 0.355 + 0.51 * j, 0.331, 0.277, 0.048, "0d1328", "plastic", rx=90)
                a.hoop(0, 0.355 + 0.51 * j, 0.363, 0.151, accent, "lit", k="wire")
        p = n.at(3.834, 2.707, 2.87)
        p.box(0, 1.543, 0, 1.146, 3.09, 2.383, "242c40", "metal", r=0.063)
        p.box(-0.568, 1.556, 0, 0.054, 2.87, 2.09, "26395d", "glass", r=0.027)
        for j in range(3):
            for s in [-1, 1]:
                p.hoop(0, 0.621 + 0.891 * j, s * 1.203, 0.35, accent if j != 1 else "a063ff", "lit")
                p.cyl(0, 0.621 + 0.891 * j, s * 1.22, 0.553, 0.036, "151a39", "plastic", rx=90)
                p.cyl(
                    0,
                    0.621 + 0.891 * j,
                    s * 1.247,
                    0.233,
                    0.025,
                    accent if j != 1 else "a063ff",
                    "lit",
                    rx=90,
                )
            p.box(-0.607, 0.537 + j * 0.821, 0.601, 0.06, 0.092, 0.606, accent, "lit")
        p.box(-0.612, 1.419, -0.612, 0.031, 2.129, 0.065, accent, "lit")
    plant(n, -3.791, 2.69, 3.87, 0.578, "eefdfb", "5ec071")
    n.cyl(-3.383, 3.074, 1.855, 0.58, 0.735, "fd6245", "plastic")
    n.cyl(-3.383, 3.426, 1.855, 0.523, 0.048, "422a23", "plain")
    n.hoop(-3.714, 3.087, 1.85, 0.218, "fd6245", "plastic", k="fat")
    n.tile(-3.383, 3.09, 1.558, 0.351, 0.351, icon("bolt", "fff9db"), ry=180)


def plays(
    n,
    who,
    frame,
    *,
    x=0,
    z=0,
    y=0,
    yaw=0,
    mood="smile",
    head=(7, 0, 0),
    body=(2, 0, 0),
    specs=None,
    phase=0,
    faceframe=0,
    typing=1,
    arms=None,
    blink=None,
    scale=1,
    **kwargs,
):
    t = frame / 30
    p = phase + t * 21
    if arms is None:
        arms = [
            (-82.75 + 2.77 * sin(p) * typing - body[0] * 0.37, 14 + 1.55 * cos(p * 0.71), 4),
            (-83.4 + 1.98 * sin(p * 1.16) * typing - body[0] * 0.38, -5 + 0.95 * cos(p * 0.56), 0),
        ]
    return actor(
        n,
        who,
        x,
        y,
        z,
        yaw,
        t=t,
        seat=True,
        mood=mood,
        head=head,
        body=body,
        specs=specs,
        arms=arms,
        phase=phase,
        speak=faceframe,
        blink=blink,
        scale=scale,
        **kwargs,
    )


def gaming_station(n, accent="59b9ff", mode="brand", detailed=False):
    chair(n, color=accent, office=detailed)
    for i in (-1, 1):
        for z in [1.25, 3.648]:
            n.box(i * 2.353, 1.237, z, 0.147, 2.474, 0.167, "353b57", "metal", r=0)
    n.box(0, 2.564, 2.508, 5.364, 0.247, 2.95, "e8a057", "oak", r=0.031)
    n.box(0, 2.48, 3.984, 5.146, 0.053, 0.018, accent, "lit", r=0.005)
    n.box(0, 2.7, 1.865, 4.21, 0.034, 1.191, "28324a", "cloth")
    monitor(n, y=4.31, z=3.24, w=4.46, mode=mode, compact=not detailed, accent=accent)
    keyboard(n, mini=not detailed)
    mouse(n, accent=accent)
