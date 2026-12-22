"""A three-second sprint simulated on the same road the replay revisits."""

from challenge import *
from math import degrees


def axis(n, base, forward):
    k = unit(v(*forward))
    seed = v(0, 1, 0) if abs(k[1]) < 0.95 else v(1, 0, 0)
    i = unit(np.cross(seed, k))
    j = np.cross(k, i)
    m = I.copy()
    m[:3, :3] = np.column_stack((i, j, k))
    m[:3, 3] = base
    return Node(n.world, n.m @ m)


@lru_cache(None)
def grabber():
    w = World()
    b = w.root
    # Gold twin claws, each with a little folded-down barb.
    for sign in (-1, 1):
        p = b.at(s=(sign, 1, 1))
        ps = [
            (0.022, 0, 0.396),
            (0.185, 0, 0.302),
            (0.309, 0, 0.13),
            (0.295, 0, -0.076),
            (0.195, 0, -0.196),
            (0.082, 0, -0.232),
        ]
        for a, z in zip(ps, ps[1:]):
            p.line(a, z, 0.106, "ffa020", "metal", k="box", depth=0.148)
            p.ball(*a, 0.121, 0.131, 0.119, "ffc024", "metal", detail="pearl")
        p.draw("tri", 0.103, 0.004, -0.214, 0.192, 0.186, 0.143, "ffe377", "metal", ry=90, rz=68)
        p.cyl(0.249, 0, 0.222, 0.068, 0.181, "fff7da", "metal", rx=-33)
    for k, (z, d, h, c) in enumerate(
        [
            (0.311, 0.226, 0.199, OCEAN),
            (0.421, 0.243, 0.088, "ffcb39"),
            (0.494, 0.19, 0.093, "ec3563"),
            (0.561, 0.162, 0.055, "173c5a"),
            (0.624, 0.127, 0.09, "ffcf33"),
        ]
    ):
        b.cyl(0, 0, z, d, h, c, "lit" if k == 2 else "metal", rx=90, k="stick")
    b.hoop(0, 0, 0.757, 0.118, "26314c", "metal", rx=90, k="fat")
    return w.finish()


def hookline(n, p0, p1, *, scale=1, claw=1, slack=0, color="ffd359", width=1):
    """p0 at the catch, p1 at the reel. Add a shallow bend while the line takes up."""
    if np.linalg.norm(p1 - p0) < 0.13:
        return
    q = axis(n, p0, p1 - p0)
    length = np.linalg.norm(p1 - p0)
    if claw:
        k = q.at(rz=-22, s=scale)
        k.paste(grabber())
        q.mark("Catch", (0.0, 0.0, 0.37 * scale), 0.63 * scale, "prop")
    begin = q.pos(0, 0, min(length * 0.76, 0.781 * scale if claw else 0))
    c = 10 if slack else 1
    old = begin
    for j in range(c):
        a = (j + 1) / c
        pt = v(*lerp(begin, p1, a))
        pt[1] -= 4 * a * (1 - a) * slack
        n.line(old, pt, 0.067 * scale * width, "392244", "plastic")
        n.line(
            old + v(0, 0.015 * width * scale, 0.0),
            pt + v(0, 0.015 * width * scale, 0.0),
            0.056 * scale * width,
            color,
            "lit",
        )
        old = pt


def hookpoint(rig):
    return rig["torso"].pos(0.216, 0.712, -0.909)


def reel(n, p, aim, scale=1):
    k = axis(n, p, aim - p).at(s=scale)
    k.box(0, 0, 0.144, 0.757, 0.62, 1.107, "443057", "metal", r=0.161)
    k.box(0, 0, 0.383, 0.793, 0.672, 0.528, "f15ea9", "plastic", r=0.116)
    k.cyl(0, 0, 0.828, 0.581, 0.569, OCEAN, "metal", rx=90, k="stick")
    for j in range(3):
        k.cyl(0, 0, 0.753 + j * 0.16, 0.592, 0.048, "ffd455", "metal", rx=90, k="stick")
    k.cyl(0, 0, 1.132, 0.441, 0.104, "ffe36c", "lit", rx=90, k="stick")
    k.cyl(0, 0, 1.196, 0.248, 0.041, "1c2948", "plain", rx=90, k="stick")
    for s in (-1, 1):
        k.cyl(0.403 * s, 0.027, 0.323, 0.529, 0.116, "233154", "metal", rz=90)
        k.cyl(0.467 * s, 0.027, 0.323, 0.398, 0.049, "ffcc34", "metal", rz=90)
        k.tile(0.498 * s, 0.027, 0.323, 0.327, 0.324, icon("flower", "fff5cf"), "panel", ry=90 * s)
    return k.pos(0, 0, 1.207)


def location(f):
    x = 1.816 + 0.272 * sin((f - 610) * 0.145) - 0.561 * sm(f, 677, 698)
    z = 700 - f + 1.528 * hang(f, 610, 18)
    y = 0.036 + 5.711 * hang(f, 656, 25)
    return v(x, y, z)


def sprint(n, f, look=0, mood=None, tilt=0):
    x, y, z = location(f)
    phase = (f - 608) * pi / 6
    step = sin(phase)
    s = cos(phase)
    jump = hang(f, 656, 25)
    j = sm(f, 656, 662) * (1 - sm(f, 674, 681))
    h = 0.018 + 0.073 * abs(step) + 0.187 * step * step
    lean = 24 + 5 * pulse(f, 609, 613, 625) - 18 * jump + 8 * pulse(f, 679, 682, 688)
    mov = step * (1 - j) + j * (0.95 - 0.17 * sm(f, 663, 677))
    r = actor(
        n,
        "hero",
        x,
        y + h * (1 - j),
        z,
        180,
        t=f / 30,
        mood=mood or ("evil" if f < 618 else "grin" if 663 < f < 677 else "proud"),
        head=(-lean * 0.918 + 7 * jump + tilt, look - 6 * mov, -3 * s + 6 * jump),
        body=(lean, 8 * mov - 6 * jump, 2.38 * mov + 6 * jump),
        arms=[
            (-12 - mov * 67 - 49 * j, 4 - 12 * mov, -11 - 22 * j),
            (-12 + mov * 65 - 19 * j, -4 + 8 * mov, 10 + 36 * j),
        ],
        legs=[(52 * mov + 6 * j, 4 + 17 * j, -2 - 7 * j), (-52 * mov - 16 * j, -4 - 4 * j, 2 + 9 * j)],
        blink=False,
    )
    return r


def footsteps(n, f):
    for j, hit in enumerate([610, 616, 622, 629, 635, 641, 647, 652, 656, 681, 687, 693, 699]):
        if 0 <= f - hit < 13.75:
            x, y, z = location(hit)
            chips(
                n,
                (x + 0.545 * (-1) ** j, 0.063, z + 0.312),
                f - hit,
                ICEBLUE,
                r=1.051 if hit in (610, 681) else 0.366,
                seed=j * 23,
                count=24 if hit in (610, 681) else 12,
            )


def racer(f):
    scene = (
        "Launch"
        if f < 629
        else "Arcade"
        if f < 656
        else "Vault"
        if f < 681
        else "Home straight"
        if f < 697
        else "Finish"
    )
    x, y, z = location(f)
    w = setstreet(f, scene, z)
    n = w.root
    spectators(w, f, z, excite=0.66)
    if z < 29:
        n.at(0, 0.176, -12.668).paste(prizepc())
    if f < 632:
        start = n.at(0, 0, START, ry=180)
        marshalf(580 + (f - 610) * 0.12, start.at(6.617, 0, 2.766))
        if f <= 628:
            actor(
                start,
                "gran",
                2.16,
                0.037,
                -0.995,
                -4,
                t=f / 30,
                legwear=slippers(),
                specs=1,
                arms=[(-16 - 74 * sm(f, 610, 614), -13, -6), (-16, 5, 8)],
                head=(6, -16, 4.281),
                mood="proud",
            )
    if f < 629:
        look = 13 * sin((f - 610) * 0.33)
    elif f < 656:
        look = 37 + 9 * sin((f - 629) * 0.134)
    elif f < 681:
        look = 36 - 17 * sm(f, 656, 677)
    elif f < 697:
        look = -15
    else:
        look = 0
    run = sprint(n, f, look)
    # A real clue goes by at full speed. It is the same catch as in the replay.
    if 616 <= f < 692:
        a = hookpoint(run)
        b = v(x - 2.125, 2.358 + 0.829 * max(y, 5.54 * hang(f - 6, 656, 25)), z + 12.672)
        hookline(n, a, b, scale=0.81, width=0.56)
    gust(
        n,
        x,
        y,
        z,
        f,
        direction=180,
        travel=1 if f < 681 else 0.42,
        amt=0.875 if f < 629 else 0.745 if f < 681 else 0.22 if f < 697 else 0.65,
    )
    footsteps(n, f)
    if f < 629:
        rail(
            w,
            f,
            [
                (610, -1.207, 2.262, -10.07, 0, 3.141, -0.647, 59.648, -4.27),
                (614, -0.398, 4.508, -11.829, 0.216, 3.241, -0.342, 59.788, 2.647),
                (617, 1.891, 5.907, -10.442, 0.106, 3.081, -0.735, 58.239, 5.216),
                (622, -1.797, 2.113, -9.769, 0.163, 2.927, -0.676, 58.927, -5.491),
                (629, -5.254, 1.486, -7.006, 0.031, 2.592, -0.669, 61.329, -2.253),
            ],
        )
        shift(w, x, 0, z)
        for hit in (610, 616, 622):
            kick(w, f, hit, 0.17, 6)
            bump(w, f, hit - 1, hit + 1, hit + 5, 0.078, -1.26)
    elif f < 656:
        rail(
            w,
            f,
            [
                (629, -8.126, 1.323, -4.388, 0.0, 2.724, -1.172, 57.772, 4.123),
                (634, -9.297, 3.381, -3.067, 0.02, 3.174, -0.631, 58.812, 1.842),
                (641, -9.006, 4.413, -1.946, 0, 3.139, -0.086, 58.236, -2.918),
                (648, -8.987, 3.981, -1.187, 0.0, 2.868, -0.21, 56.897, -4.723),
                (656, -7.436, 3.232, 3.947, 0.0, 2.711, -0.643, 57.961, 3.774),
            ],
        )
        shift(w, x, 0, z)
    elif f < 681:
        u = eased(f, 656, 681)
        angle = radians(14 + 100 * u)
        d = 10.461 - 0.73 * u
        target = 2.416 + y * 0.663
        w.camera(
            (x - d * sin(angle), 12.573 + 1.816 * sin(u * pi) - 6.04 * u, z + d * cos(angle)),
            (x * 0.951, target, z - 2.159 * (1 - sm(u, 0, 0.48)) - 0.257),
            64.252 + 9.722 * sin(u * pi),
            4.491 - 8.891 * u,
        )
        kick(w, f, 656, 0.083)
    elif f < 697:
        rail(
            w,
            f,
            [
                (681, 3.042, 3.518, 7.972, -0.23, 3.782, -2.546, 56.677, 5.134),
                (686, 1.895, 4.716, 7.884, -0.601, 4.616, -2.812, 58.235, 2.13),
                (694, -0.263, 4.843, 8.521, -0.83, 4.354, -4.49, 57.212, -2.232),
                (697, -0.849, 4.504, 8.462, -0.782, 3.868, -4.218, 58.516, -4.35),
            ],
        )
        shift(w, x, 0, z)
        kick(w, f, 681, 0.179)
    else:
        rail(
            w,
            f,
            [
                (697, -1.651, 3.354, -12.886, 0.112, 4.67, 0.094, 57.797, 3.428),
                (700, -0.934, 3.012, -10.141, 0.163, 4.013, 0.046, 60.153, 1.311),
                (703, -0.34, 3.029, -7.737, 0.121, 3.407, 0.373, 61.315, -1.765),
            ],
        )
        shift(w, x, 0, z)
        # Two barely visible flashes wink past the finish camera before blue.
        for j, c in enumerate(("ffc13e", "ff7dd1")):
            r = f - 696.917 - j * 1.336
            if 0 <= r <= 6.063:
                gust(
                    n,
                    -2.119 + 1.39 * j,
                    2.53 + sin(r * pi / 6),
                    1.743 - r * 3.65,
                    f,
                    direction=180,
                    amt=1.09,
                    col=c,
                    travel=1.214,
                    scale=0.62,
                )
        kick(w, f, 700, 0.133)
    w.meta["shutter"] = 0.17 if f < 629 else 0.241 if f < 656 else 0.225
    w.meta["base"] = 0.793 if f < 629 else 0.812 if f < 656 else 0.781
    return w


def frame(f):
    if f < 703:
        return racer(f)
    return result(f)


# Behind the finish arch. The blue runner comes to rest four studs beyond the line.
def finishset(f, title):
    w = setstreet(f, title, 0)
    spectators(w, f, 0, 0.81)
    return w, w.root.at(0, 0, -4.91, ry=180)


def fromfinish(w):
    w.eye = v(-w.eye[0], w.eye[1], -4.91 - w.eye[2])
    w.aim = v(-w.aim[0], w.aim[1], -4.91 - w.aim[2])
    return w


def confetti(n, f, born=700, dur=52, count=165):
    rng = random.Random(30131)
    for j in range(count):
        u = (f - born - rng.uniform(-6.0, 9.2)) / (dur * rng.uniform(0.78, 1.52))
        s = (-1) ** j
        if not (0 < u < 1):
            continue
        y = 4 * u * (1 - u) * rng.uniform(6.7, 12.58)
        x = s * (6.34 - rng.uniform(3.21, 13.4) * u) + 0.18 * cos(u * 18 + 2.55 * j)
        z = rng.uniform(-5.71, 1.115)
        if abs(x + 1.6) < 1.9 and y < 5.4:
            z -= 2.036
        a = rng.uniform(0.073, 0.191)
        n.box(
            x,
            y,
            z,
            a * 0.624,
            a * 1.418,
            0.027,
            [GUM, BUTTER, ICE, "fff9da", "0ff7aa", "994eff", SCARLET][j % 7],
            "lit",
            rx=217 * j + u * 424,
            ry=137 * j + u * 827,
            rz=112 * j + u * 723,
            r=0.006,
        )


@lru_cache(None)
def stopwatch():
    w = World()
    n = w.root
    for side in (-1, 0, 1):
        p = n.at(rz=41 * side)
        p.cyl(0, 0.965, 0, 0.235, 0.259, "172849", "metal", k="stick")
        p.cyl(0, 1.08, 0, 0.352, 0.132, MUSTARD if side else SCARLET, "plastic", k="stick")
    for d, h, z, c, m in [
        (1.911, 0.354, 0, OCEAN, "metal"),
        (1.838, 0.14, 0.164, BUTTER, "metal"),
        (1.645, 0.108, 0.208, "fff2b1", "lit"),
        (1.533, 0.09, 0.241, "102042", "plastic"),
    ]:
        n.cyl(0, 0, z, d, h, c, m, rx=90)
    for j in range(24):
        b = n.at(0, 0, 0.299, rz=j * 15)
        b.box(
            0,
            0.666,
            0,
            0.033,
            0.116 if j % 3 == 0 else 0.058,
            0.015,
            MILK if j % 6 else MUSTARD,
            "lit",
            r=0.004,
        )
    n.box(0, 0.006, 0.318, 1.781, 0.732, 0.103, "0c142e", "plastic", r=0.043)
    word(n, -0.066, 0.006, 0.383, 1.386, 0.583, "3.00", "66fff1", font="Barlow-ExtraBold.ttf", pad=0.003)
    word(n, 0.673, -0.071, 0.383, 0.207, 0.281, "s", "fff5cc", pad=0.004)
    n.tile(0, -0.469, 0.314, 0.181, 0.174, icon("star", BUTTER))
    return w.finish()


@lru_cache(None)
def podium(place):
    w = World()
    n = w.root
    deep, main, high, face, ink = (
        ("8e5017", "ffa924", "fff18a", "ffc836", "5a260f")
        if place == 1
        else ("566784", "a7c7da", "ffffff", "dceaff", "202f50")
        if place == 2
        else ("6f2e12", "cd692b", "ffd892", "ee8c44", "4e1f19")
    )
    for s in (-1, 1):
        b = n.at(s=(s, 1, 1))
        b.line((0.66, 1.144, -0.203), (0.093, 0.401, -0.024), 0.227, "df214c", "cloth", k="box", depth=0.061)
        b.line((0.642, 1.127, -0.151), (0.133, 0.418, 0.016), 0.046, "fff2b3", "cloth", k="box", depth=0.027)
    n.hoop(0, 0.523, 0.015, 0.142, main, "metal", k="fat")
    n.cyl(0, 0, 0.065, 1.303, 0.223, deep, "metal", rx=90)
    n.cyl(0, 0, 0.182, 1.227, 0.097, main, "metal", rx=90)
    n.cyl(0, 0, 0.236, 1.06, 0.042, face, "plastic", rx=90)
    n.hoop(0, 0, 0.251, 0.562, high, "metal", k="wire")
    word(
        n,
        -0.024,
        0.0,
        0.266,
        0.952,
        0.526,
        ["", "1st", "2nd", "3rd"][place],
        ink,
        font="Anton-Regular.ttf",
        pad=0,
    )
    return w.finish()


def award(rig, place, f, size=1, glint=0):
    if size <= 0.001:
        return
    q = rig["torso"].at(0, -0.137, 0.691, rx=-2.847, rz=2.161 * sin((f - 775) * 0.236), s=size)
    q.paste(podium(place))
    if glint:
        sparkle(q.at(0.354, 0.416, 0.285), (f - glint) / 9, 0.224)
        sparkle(q.at(-0.482, -0.312, 0.285), (f - glint - 4) / 8, 0.176)
    return q


def result(f):
    scene = (
        "Arrival"
        if f < 715
        else "Three flat"
        if f < 747
        else "Double take"
        if f < 775
        else "Bronze"
        if f < 795
        else "Two runners"
    )
    w, n = finishset(f, scene)
    sk = sm(f, 703, 711)
    st = sm(f, 710, 719)
    z = -1.91 * (1 - clamp((f - 703) / 6)) ** 2
    lift = hang(f, 711, 11)
    watch = pop(f, 713, 723, 0.879) * (1 - sm(f, 745, 752))
    jolted = sm(f, 746, 750)
    dread = sm(f, 753, 766)
    gasp = pop(f, 773, 780, 1.8)
    recover = sm(f, 789, 798)
    protest = pop(f, 798, 809, 1.179)
    charge = sm(f, 818, 829)
    lean = 23 - 41 * sk + 17 * st + 11 * dread - 24 * gasp + 13 * recover + 6 * protest
    m = (
        "proud"
        if f < 717
        else "grin"
        if f < 733
        else "smug"
        if f < 747
        else "side"
        if f < 755
        else "huh"
        if f < 764
        else "baffled"
        if f < 775
        else "gasp"
        if f < 795
        else "shout"
        if f < 816
        else "sweat"
    )
    r = actor(
        n,
        "hero",
        -1.566,
        0.026 + 0.296 * lift + 0.337 * hang(f, 774, 10) + 0.273 * hang(f, 802, 10),
        z,
        6 + 6 * sk - 14 * st + 14 * recover - 20 * charge,
        t=f / 30,
        mood=m,
        head=(
            -lean * 0.866 - 6 + 5 * watch + 19 * dread - 18 * gasp + 5 * recover,
            -6 + 15 * watch - 8 * dread + 29 * recover - 59 * charge,
            4 - 11 * st + 19 * jolted - 19 * gasp + 11 * recover,
        ),
        body=(
            lean,
            -4 + 7 * sk - 7 * watch + 11 * recover,
            -4.3 + 6 * sk - 5 * watch + 7 * dread - 7 * gasp + 4 * recover + 3 * charge,
        ),
        arms=[
            (
                -76 + 35 * sk - 97 * st + 124 * jolted - 64 * gasp + 54 * recover - 48 * protest,
                -2 - 14 * sk,
                -16 - 39 * sk + 34 * st + 11 * jolted - 54 * gasp + 51 * recover - 33 * protest,
            ),
            (
                19 - 56 * sk - 38 * st + 63 * jolted - 72 * gasp + 65 * recover - 75 * protest,
                4 - 19 * watch - 4 * gasp,
                12 + 26 * sk - 27 * st + 8 * jolted + 49 * gasp - 57 * recover + 14 * protest,
            ),
        ],
        legs=[(-27 + 20 * sk + 26 * lift, 1, -1 - 5 * sk), (34 - 32 * sk - 16 * lift, -3, 1 + 6 * sk)],
        blink=746.5 <= f < 748 or 801.5 <= f < 803,
        speak=speak(f, 17) or speak(f, 20),
    )
    if watch > 0.001:
        hp = r["hand"][1].pos(0, -0.363, 0.022)
        k = w.root.at(
            *hp,
            ry=167 + 7 * watch,
            rx=-5 + 6 * watch,
            rz=-19 * (1 - watch) + 5 * sin((f - 719) * 0.173),
            s=0.695 * watch,
        )
        k.paste(stopwatch())
        sparkle(k.at(0.636, 0.492, 0.416), (f - 721) / 10, 0.316)
        sparkle(k.at(-0.726, -0.346, 0.466), (f - 732) / 10, 0.22)
    award(r, 3, f, pop(f, 773.625, 780, 1.625), 777)
    if f < 768:
        confetti(n, f)
        for j in range(3):
            chips(
                n,
                (-1.424 + 0.613 * (-1) ** j, 0.063, -1.712 + j * 0.663),
                f - 703 - 2 * j,
                ICEBLUE,
                r=0.638,
                seed=j * 23,
                count=16,
            )
    if f < 715:
        rail(
            w,
            f,
            [
                (703, -1.72, 2.911, 6.223, -1.427, 3.456, -1.486, 60.123, -2.681),
                (708, -3.866, 2.041, 8.936, -1.297, 3.272, -0.451, 57.662, 3.16),
                (715, -2.257, 3.029, 9.362, -1.311, 3.058, -0.043, 55.268, 1.812),
            ],
        )
        kick(w, f, 706, 0.178)
        w.meta["base"] = 0.806
        w.meta["shutter"] = 0.128
    elif f < 747:
        rail(
            w,
            f,
            [
                (715, -1.81, 4.385, 8.318, -1.172, 3.576, 0.821, 50.571, 5.691),
                (722, -0.173, 4.97, 7.483, -0.732, 3.746, 1.063, 51.683, -3.091),
                (736, -0.312, 4.379, 7.379, -0.733, 3.713, 1.132, 51.419, -1.3),
                (747, -0.691, 4.137, 7.104, -0.766, 3.643, 1.028, 51.469, 1.587),
            ],
        )
        kick(w, f, 717, 0.071)
        w.meta["base"] = 0.795
    elif f < 775:
        rail(
            w,
            f,
            [
                (747, -0.717, 5.473, 5.888, -1.694, 4.421, 0.168, 44.917, -2.21),
                (754, -1.962, 5.128, 5.354, -1.876, 4.318, 0.223, 45.581, -4.169),
                (763, -2.561, 5.841, 5.198, -2.116, 4.395, 0.381, 44.772, -2.147),
                (767, -2.403, 6.762, 5.128, -2.139, 4.471, 0.585, 44.949, 4.193),
                (775, -1.352, 6.391, 5.171, -1.877, 4.307, 0.471, 44.137, 3.605),
            ],
        )
        kick(w, f, 747, 0.105)
        kick(w, f, 764, 0.107)
        w.meta["base"] = 0.773
    elif f < 795:
        rail(
            w,
            f,
            [
                (775, -1.422, 4.233, 5.316, -1.434, 3.376, 0.267, 43.772, -3.639),
                (778, -1.772, 4.432, 6.187, -1.264, 3.782, 0.259, 46.856, 4.984),
                (786, -2.43, 4.241, 6.482, -1.423, 3.653, 0.129, 48.134, 3.56),
                (795, -2.497, 4.031, 6.573, -1.433, 3.602, -0.152, 48.772, 1.388),
            ],
        )
        kick(w, f, 775, 0.228)
        w.meta["base"] = 0.814
    else:
        gran = actor(
            n,
            "gran",
            2.186,
            0.057 + 0.212 * hang(f, 801, 8),
            -0.448,
            -27,
            t=f / 30,
            legwear=slippers(),
            specs=1,
            mood="smug" if f < 810 else "wink" if f < 821 else "proud",
            head=(-6, -12 + 26 * protest, 8 - 14 * protest),
            body=(-2, 8, 7 - 10 * protest),
            arms=[(-8 - 5 * protest, 4, -3), (-17 - 116 * protest, 2, 7 + 12 * protest)],
            legs=[(3, -2, -2), (-2, 4, 4)],
            blink=False,
        )
        award(gran, 2, f, 1)
        rail(
            w,
            f,
            [
                (795, -2.238, 4.756, 8.784, -1.429, 3.775, -0.082, 54.473, -1.053),
                (801, -0.412, 5.315, 9.713, 0.036, 3.336, -0.2, 68.633, 2.137),
                (806, 1.179, 5.211, 10.122, 0.378, 3.163, -0.187, 71.968, 3.013),
                (818, 0.92, 4.412, 10.147, 0.389, 3.114, -0.138, 71.991, -1.758),
                (829, -2.051, 4.848, 8.142, -1.068, 3.809, -0.01, 51.326, -3.767),
            ],
        )
        kick(w, f, 805, 0.276)
        w.meta["base"] = 0.776
        if f > 821:
            w.meta["shutter"] = 0.19
    return fromfinish(w)
