"""What Kevin's telephoto caught. Stunt and finish are viewed from several physical cameras."""

from race import *
from room import room
from PIL import Image, ImageDraw
from town_timing import cv
from projector import look


def catcam(f, zoom=False):
    a = 1236 if zoom else 829
    t = f - a
    w, n = startset(f, "Zoom" if zoom else "The cameraman")
    table = n.at(6.498, 2.226, 1.829)
    table.box(0, -1.124, 0, 3.369, 2.178, 2.226, OCEAN, "plastic", r=0.09)
    table.box(0, -0.106, 0, 3.508, 0.19, 2.453, MUSTARD, "metal", r=0.052)
    checker(table.at(0, -0.416, 1.116), 3.261, 0.429, 15, 2)
    table.tile(0, -1.318, 1.131, 1.207, 1.21, icon("paw", "ffc45a"), "panel")
    swivel = pop(t, -0.6, 8, 2.35)
    tap = sm(t, 13, 16) if zoom else sm(t, 23, 27)
    # A click of the paw, on the red shuttle key right beside the lens.
    p = table.at(-0.442, 0.035, -0.106, rx=-4 + 9 * swivel, ry=-13 + 18 * swivel, rz=5 - 11 * swivel)
    panel = table.at(0.72, 0.103, 0.694, rx=-6, ry=-9)
    panel.box(0, 0.084, 0.013, 0.841, 0.353, 0.737, "202641", "plastic", r=0.092)
    button = panel.at(0, 0.414 - 0.164 * tap, 0.066)
    button.cyl(0, -0.087, 0, 0.643, 0.18, SCARLET, "plastic", k="stick")
    button.cyl(0, -0.019, 0, 0.636, 0.066, "ff5846", "plastic", k="stick")
    panel.box(0, 0.112, 0.419, 0.516, 0.069, 0.038, "6afdfd", "lit", r=0.012)
    pose = button.pos(-0.047, 0.048 + (0.212 + 0.389 * pulse(t, 7, 17, 27)) * (1 - tap), -0.068)
    h = cat(
        p,
        f / 30,
        mood="stun" if not zoom and t < 8 else "locked" if t < 19 or zoom else "wink",
        head=(5 + 14 * tap, -12 + 27 * swivel, 10 - 17 * swivel + 17 * tap),
        tailSide=-1,
        pad=pose,
        blink=not zoom and 8 <= t < 10,
    )
    q = table.at(-0.598, 0.472, 1.133, rx=3.24 - 3 * tap, ry=-9 + 9 * tap, s=1.009)
    camera(q, not bool(tap))
    if zoom:
        rail(
            w,
            t,
            [
                (0, 1.651, 2.011, 5.464, -0.102, 1.404, 0.351, 51.631, -4.41),
                (8, 0.514, 2.069, 4.474, -0.088, 1.311, 0.511, 51.215, 3.449),
                (17, -0.804, 1.186, 2.965, -0.534, 0.672, 1.066, 47.73, -3.872),
                (20, -0.77, 0.713, 2.471, -0.663, 0.593, 1.322, 45.213, -1.892),
            ],
        )
    else:
        rail(
            w,
            t,
            [
                (0, -1.775, 1.848, 5.279, -0.364, 1.368, 0.395, 51.727, 5.278),
                (5, -0.978, 1.907, 4.811, -0.319, 1.346, 0.322, 50.937, -2.083),
                (12, 0.297, 2.243, 5.507, -0.215, 1.393, 0.362, 54.229, -4.419),
                (22, 0.825, 2.433, 5.197, -0.148, 1.258, 0.659, 51.67, 1.552),
                (28, 0.062, 1.736, 4.406, -0.154, 0.908, 0.925, 52.212, -2.934),
            ],
        )
    shift(w, 6.498, 2.226, 1.829)
    kick(w, t, 1, 0.057)
    w.meta["base"] = 0.786
    return fromstart(w)


def tape_fx(out, f):
    w, h = out.size
    a = np.asarray(out).copy()
    a[:, :, 0] = np.roll(a[:, :, 0], round(w * 0.0063), axis=1)
    a[:, :, 2] = np.roll(a[:, :, 2], -round(w * 0.0054), axis=1)
    for j in range(3):
        y = round((0.113 * j + 0.139 * f) % 1 * h)
        k = round(h * (0.031 - 0.009 * j))
        a[y : y + k] = np.roll(a[y : y + k], int((j + 1) * sin(f * 3) * 0.042 * w), axis=1)
    a[:: max(2, round(h * 0.003))] = np.uint8(a[:: max(2, round(h * 0.003))] * 0.77)
    out.paste(Image.fromarray(a))
    d = ImageDraw.Draw(out, "RGBA")

    def shape(coord):
        return [(round(x * w), round(y * h)) for x, y in coord]

    for j in [-1, 0]:
        x = 0.509 + j * 0.119
        y = 0.487
        c = shape([(x, y), (x + 0.111, y - 0.044), (x + 0.111, y + 0.044)])
        d.polygon(c, fill=(245, 255, 255, 243))
        d.line(c + [c[0]], width=max(1, round(w * 0.005)), fill=(16, 25, 48, 230), joint="curve")


def tape(f):
    r = 697.6 - 52.6 * eased(f, 857, 872)
    w = racer(r)
    w.scene = "Rewind"
    w.meta["shutter"] = 0
    w.meta["accent"] = tape_fx
    w.meta["tags"] = [("cam", "REWIND", 0.236, 0.13, 0.342, 0)]
    return w


def tagged(w):
    w.meta["tags"] = [("cam", "REPLAY", 0.222, 0.128, 0.324, 0)]
    return w


def circle(w, mark, f, start, duration, strength=0.93):
    head = next((x for x in reversed(project(w)) if x[0] == mark), None)
    if not head:
        return

    def draw(out, f):
        t = f - start
        if not 0 < t < duration:
            return
        W, H = out.size
        x, y = head[1] * W, head[2] * H
        radius = (
            max(0.106 * W, (head[3] * 0.838 + 0.021) * H)
            * strength
            * (1 + 0.234 * (1 - sm(t, 0, 8)) + 0.044 * sin(0.41 * t))
        )
        deg = sm(t, 0, 6) * 360
        paper = Image.new("RGBA", (W, H))
        pen = ImageDraw.Draw(paper)
        for k, c in [(0.028, "151b32"), (0.021, "fff5bd"), (0.014, "fe224d")]:
            z = round(W * k)
            r = radius + 0.5 * z
            pen.arc((x - r, y - r, x + r, y + r), 226, 226 + deg, fill="#" + c, width=max(1, z))
        out.paste(paper, (0, 0), paper.getchannel(3))

    w.meta["accent"] = draw


def evidence(f):
    dt = f - 872
    r = 645 + 1.23 * sm(f, 871, 891) + 0.611 * sm(f, 893, 924)
    x, y, z = location(r)
    w = setstreet(f, "Tiny hook", z)
    n = w.root
    spectators(w, r, z, 0.71)
    runner = sprint(n, r, 32)
    a = hookpoint(runner)
    b = v(x - 2.125, 2.358, z + 12.672)
    hookline(n, a, b, scale=0.81, width=0.56)
    rail(
        w,
        f,
        [
            (872, -7.635, 1.637, -2.824, 0.021, -0.08, -1.19, 56.82, -4.137),
            (882, -5.378, 1.593, 4.495, 0.165, -0.062, -0.573, 54.241, 1.337),
            (892, -3.004, 1.686, 3.965, -0.041, -0.122, 0.033, 48.718, 3.621),
            (902, -1.93, 1.383, 2.342, -0.062, -0.009, 0.279, 44.912, -2.628),
            (913, -1.692, 1.133, 1.969, -0.091, -0.073, 0.245, 42.769, -6.802),
            (924, -1.578, 1.286, 1.958, -0.081, -0.034, 0.294, 43.977, -3.431),
        ],
    )
    shift(w, *a)
    circle(w, "Catch", f, 889, 35, 1.05)
    if f < 885:
        w.meta["shutter"] = 0.199
    bump(w, f, 911, 914, 920, 0.076, 1.885)
    w.meta["base"] = 0.793
    return tagged(w)


def fire(f):
    # Revisit the moment when both runners were still at the start, then follow the line in.
    r = 613.62 + (f - 924) * 0.134
    x, y, z = location(r)
    w = setstreet(f, "The shot" if f < 935 else "The catch", z)
    n = w.root
    spectators(w, r, z, 0.42)
    hero = sprint(n, r, 7)
    a = hookpoint(hero)
    flash = pulse(f, 924, 926, 931)
    tight = sm(f, 939, 954)
    pose = sm(f, 922, 933)
    gran = actor(
        n,
        "gran",
        -2.16 + 0.407 * tight,
        0.061 + 0.068 * tight,
        START + 0.994 - 1.785 * tight,
        148,
        t=f / 30,
        mood="evil" if f < 929 else "proud",
        head=(-6 + 4 * flash, -4 + 13 * pose, -8 + 3 * pose),
        body=(4 - 8 * flash - 9 * pose, 3 + 6 * pose, 3 - 5 * pose),
        arms=[(-92 - 17 * flash - 3 * pose, 2 + 9 * pose, -8), (-11 + 32 * pose, 6, 11 + 30 * pose)],
        legs=[(3 - 33 * tight, -5, -3), (-4 + 22 * tight, 1, 6)],
        legwear=slippers(),
        specs=1,
        blink=False,
    )
    m = gran["hand"][0].pos()
    b = reel(n, m, a, 0.849)
    u = clamp((f - 925) / 10)
    p = v(*lerp(b, a, u))
    if u > 0.08:
        hookline(n, p, b, scale=0.81, slack=0.177 * hang(f, 927, 23), width=0.82)
    sparkle(n.at(*b, ry=166), (f - 924) / 8, 0.748)
    star_sweep(n.at(*a, ry=-31), f, 934, 13, 0.489)
    if f < 935:
        rail(
            w,
            f,
            [
                (924, 3.327, 4.81, 87.284, -1.519, 4.034, 90.481, 52.391, 2.117),
                (928, 4.346, 4.617, 87.015, -1.319, 3.919, 89.992, 51.376, -2.131),
                (932, 5.383, 4.888, 87.719, 0.403, 3.763, 88.452, 53.637, -4.142),
                (935, 5.842, 5.132, 89.019, 1.613, 3.734, 86.383, 51.284, 1.773),
            ],
        )
        w.aim = v(*lerp(w.aim, p, sm(f, 926, 931) * 0.965))
        kick(w, f, 925, 0.097)
        w.meta["shutter"] = 0.181
    else:
        rail(
            w,
            f,
            [
                (935, 2.664, 2.814, 4.523, -0.247, -0.033, 0.013, 46.122, 5.992),
                (940, 2.182, 1.797, 3.597, -0.132, -0.229, 0.122, 47.192, -3.341),
                (950, 1.433, 0.791, 3.648, -0.164, -0.266, 0.201, 45.172, -4.327),
                (957, 0.691, 1.468, 5.168, -0.116, -0.301, 0.178, 46.317, 2.632),
                (965, -0.066, 2.497, 7.143, 0.097, -0.177, -0.168, 54.349, 5.392),
            ],
        )
        shift(w, *a)
        kick(w, f, 935, 0.193)
        kick(w, f, 951, 0.09)
        if f > 957:
            w.meta["shutter"] = 0.188
    w.meta["base"] = 0.774
    return tagged(w)


def frame(f):
    if f < 857:
        return catcam(f)
    if f < 872:
        return tape(f)
    if f < 924:
        return evidence(f)
    if f < 965:
        return fire(f)
    if f < 1107:
        return flight(f)
    if f < 1236:
        return second(f)
    if f < 1255:
        return catcam(f, True)
    if f < 1301:
        return passenger(f)
    return champion(f)


def towtime(f):
    # The second angle skips the cars and dilates just the last 13 studs.
    if f < 1009:
        return 631 + (f - 965) * 6 / 7
    return 686.56 + 0.08724 * (f - 1009)


def flier(n, f, hero, hint=True):
    r = towtime(f)
    x, y, z = location(r)
    near = sm(f, 1002, 1052)
    u = clamp((f - 1051) / 53)
    letgo = sm(f, 1049, 1057)
    apex = hang(f, 1051, 53)
    tuck = sm(f, 1058, 1068) * (1 - sm(f, 1081, 1092))
    fall = sm(f, 1081, 1104)
    rear = 12.888 - 4.437 * near
    # Shorten the gap continuously under tension. After release the runner arcs over blue.
    forward = min(1.0, u * 1.786)
    drift = 1 - (1 - clamp((u - 0.56) / 0.44)) ** 1.52
    delta = rear * (1 - forward) - 4.467 * drift
    gx = -1.783 + 0.424 * sin(r * 0.197) + 3.426 * sm(f, 1051, 1069) - 3.441 * sm(f, 1087, 1104)
    gz = z + delta
    gy = 0.059 + (0.918 + 0.143 * sin(f * 0.246)) * (1 - u) ** 2 + 8.742 * apex
    pitch = 360 * sm(f, 1061, 1094)
    wave = sin(f * 0.184)
    # Shift the pivot from hip to centre for a front somersault; no scaling of limbs.
    b = (
        n.at(gx, gy, gz, ry=161 + 5 * wave + 14 * letgo + 9 * apex - 11 * fall)
        .at(0, 2.77, 0, rx=pitch, rz=8 * apex)
        .at(0, -2.77, 0, ry=63 * apex)
    )
    gran = actor(
        b,
        "gran",
        t=f / 30,
        legwear=slippers(),
        specs=1,
        mood="smug" if f < 1010 else "evil" if f < 1052 else "grin" if f < 1084 else "proud",
        body=(-24 + 6 * wave + 19 * letgo + 21 * tuck + 3 * fall, 4 + 10 * tuck, 5.6 * wave + 7 * tuck),
        head=(
            14 - 7 * wave - 16 * letgo + 19 * tuck + 4 * fall,
            5 + 18 * wave + 17 * apex - 9 * tuck,
            8 * wave - 11 * letgo + 7 * fall,
        ),
        arms=[
            (
                -69 + 4 * wave + 58 * letgo - 54 * tuck - 74 * fall,
                11 - 7 * wave,
                -12 - 9 * wave - 58 * letgo + 57 * tuck + 15 * fall,
            ),
            (
                26 + 23 * wave - 164 * near + 92 * letgo - 12 * tuck - 31 * fall,
                11,
                13 + 7 * wave + 28 * near + 23 * letgo - 51 * tuck - 32 * fall,
            )
            if hint
            else (-123 + 4 * wave, 13, 16 + 7 * wave),
        ],
        legs=[
            (-37 + 15 * wave + 24 * letgo - 44 * tuck + 7 * fall, -3, -9 - 11 * tuck + 6 * fall),
            (-68 - 17 * wave + 97 * letgo - 57 * tuck - 31 * fall, 3, 7 + 13 * tuck - 4 * fall),
        ],
        blink=986.4 < f < 988.6 or 1049 < f < 1051,
    )
    a = hookpoint(hero)
    hand = gran["hand"][0].pos()
    target = a if f <= 1051 else v(*lerp(a, hand + v(-0.745, 1, -1.24), letgo))
    port = reel(n, hand, target, 0.849)
    if f < 1057:
        drop = sm(f, 1051, 1057)
        grab = v(*lerp(a, port, drop))
        grab[1] += 0.466 * hang(f, 1051, 6)
        hookline(n, grab, port, scale=0.81, width=1.42, slack=0.471 * hang(f, 1051, 6))
    if 1051 <= f < 1064:
        star_sweep(n.at(*a, ry=-43), f, 1050, 13, 0.83)
        sparkle(n.at(*port, ry=156), (f - 1054) / 9, 0.441)
    if hint and f < 1051:
        heel = gran["legs"][1].pos(*HEEL)
        link = heel + v(-1.053, -0.531, 4.686)
        hookline(n, heel, link, scale=0.434, width=0.76)
    gust(
        n,
        gx,
        gy,
        gz,
        f,
        direction=180,
        amt=0.861 if f < 1054 else 1.21,
        col="ff93e3",
        scale=0.91,
        travel=0.778,
    )
    if f >= 1103:
        chips(n, (gx, 0.131, gz), f - 1103, GUM, r=0.94, count=26)
    return gx, gy, gz, gran


def flight(f):
    r = towtime(f)
    x, y, z = location(r)
    scene = (
        "Hitching a ride"
        if f < 986
        else "First passenger"
        if f < 1009
        else "Closing in"
        if f < 1038
        else "Release"
        if f < 1059
        else "Slingshot"
        if f < 1102
        else "Landing"
    )
    w = setstreet(f, scene, z)
    n = w.root
    spectators(w, f, z, 0.911)
    if z < 19:
        n.at(0, 0.176, -12.668).paste(prizepc())
    above = pulse(f, 1068, 1083, 1099)
    hero = sprint(
        n,
        r,
        8 if f < 986 else 27 + 17 * above,
        "gasp" if above > 0.31 else "proud",
        -19 if f < 986 else -53 * above,
    )
    gx, gy, gz, gr = flier(n, f, hero)
    gust(n, x, y, z, f, direction=180, travel=0.826, amt=0.563)
    footsteps(n, r)
    if f < 986:
        rail(
            w,
            f,
            [
                (965, -1.481, 15.224, -7.083, 1.144, 2.719, 3.713, 64.731, 2.836),
                (972, -0.416, 14.081, -7.594, 0.906, 2.768, 4.467, 64.355, 0.617),
                (980, 0.751, 13.114, -7.882, 0.745, 2.834, 4.344, 64.583, -3.775),
                (986, 1.489, 11.216, -7.314, 0.443, 2.771, 4.765, 65.174, -4.518),
            ],
        )
        shift(w, 0, 0, z)
        w.meta["shutter"] = 0.2
    elif f < 1009:
        rail(
            w,
            f,
            [
                (986, -4.327, 2.444, -9.873, 0.38, 2.701, -0.375, 56.187, -6.49),
                (993, -3.229, 3.179, -8.747, 0.149, 2.941, -0.309, 54.802, 4.362),
                (1002, -1.182, 4.493, -7.942, 0.119, 3.049, -0.718, 53.629, 3.493),
                (1009, 0.695, 4.072, -8.23, 0.127, 2.952, -0.699, 52.772, -2.551),
            ],
        )
        shift(w, gx, gy, gz)
        kick(w, f, 989, 0.089)
        kick(w, f, 1002, 0.119)
        w.meta["shutter"] = 0.169
    elif f < 1038:
        rail(
            w,
            f,
            [
                (1009, 0.671, 10.676, 21.714, -0.618, 4.467, 4.999, 65.92, 2.372),
                (1020, -0.013, 10.361, 20.184, -0.796, 4.341, 4.273, 62.86, 0.465),
                (1031, -0.507, 8.43, 18.781, -0.477, 4.12, 4.561, 60.68, -2.325),
                (1038, -1.139, 7.112, 17.963, -0.681, 4.114, 3.532, 59.76, -3.787),
            ],
        )
        shift(w, 0, 0, z)
    elif f < 1059:
        rail(
            w,
            f,
            [
                (1038, 3.687, 5.778, -6.135, 0.892, 4.106, -0.539, 51.438, 2.864),
                (1046, 3.638, 4.753, -5.519, 1.022, 4.017, -0.511, 52.379, -2.77),
                (1051, 3.263, 4.169, -5.753, 0.926, 3.947, -0.724, 53.469, -4.657),
                (1059, 1.928, 1.827, -8.411, 0.467, 3.573, -0.283, 60.616, 3.377),
            ],
        )
        shift(w, gx, gy, gz)
        kick(w, f, 1051, 0.243)
        w.meta["shutter"] = 0.15
    elif f < 1102:
        rail(
            w,
            f,
            [
                (1059, -8.189, 8.139, 7.781, 0.719, 6.482, 3.667, 91.574, 1.716),
                (1066, -8.154, 8.218, 4.118, 0.641, 6.862, 1.931, 90.146, 1.487),
                (1076, -8.111, 7.912, 2.129, 1.376, 7.328, 0.675, 87.998, -2.358),
                (1085, -8.174, 7.534, 1.246, 1.247, 7.236, -0.743, 88.324, -3.691),
                (1091, -8.023, 7.414, 0.594, 1.032, 6.587, -1.57, 87.913, -3.371),
                (1096, -8.098, 6.671, 0.262, 0.064, 5.752, -2.366, 88.226, -2.667),
                (1102, -8.116, 5.623, -0.178, -0.162, 4.587, -2.731, 86.224, 0.787),
            ],
        )
        shift(w, 0, 0, z)
        kick(w, f, 1069, 0.139)
        w.meta["shutter"] = 0.224
    else:
        rail(
            w,
            f,
            [
                (1096, -4.188, 2.784, -11.064, -0.048, 4.983, -2.104, 65.991, 4.72),
                (1101, -2.741, 1.882, -11.993, -0.931, 4.178, -2.74, 64.474, 2.388),
                (1107, -2.298, 1.573, -11.271, -1.493, 3.221, -4.227, 59.221, -3.973),
            ],
        )
        shift(w, 0, 0, z)
        kick(w, f, 1104, 0.258)
        w.meta["shutter"] = 0.194
    w.meta["base"] = (
        0.827 if f < 986 else 0.793 if f < 1009 else 0.807 if f < 1059 else 0.799 if f < 1091 else 0.813
    )
    return tagged(w)


def retort(f):
    w, n = finishset(f, "Joyride")
    pose = sm(f, 1107, 1122)
    wink = pop(f, 1126, 1134, 1.12)
    hand = sm(f, 1108, 1116) * (1 - sm(f, 1130, 1144))
    nod = pulse(f, 1118, 1124, 1131)
    gran = actor(
        n,
        "gran",
        2.136,
        0.032,
        -0.487,
        -16 + 12 * pose,
        t=f / 30,
        mood="smug" if f < 1128 else "wink" if f < 1139 else "pleased",
        legwear=slippers(),
        specs=1,
        body=(4.12 + 5 * nod, 3.8, -7 + 10 * pose),
        head=(-2.7 + 6 * nod - 4 * wink, -8 + 11 * pose, 6 - 17 * wink),
        arms=[(-24, 0, -12), (-53 - 91 * hand, 8 * hand, 22 - 14 * hand + 9 * hand * sin(f * 0.574))],
        legs=[(4, 4, -3), (-4, -2, 7)],
        speak=speak(f, 29),
        blink=1119 < f < 1121,
    )
    h = gran["head"]
    sparkle(h.at(0.296, 0.089, 0.784), (f - 1129) / 10, 0.362)
    sparkle(h.at(0.017, 0.167, 0.764), (f - 1133) / 8, 0.18)
    actor(
        n,
        "hero",
        -1.566,
        0.08,
        -1.69,
        39,
        t=f / 30,
        mood="baffled",
        head=(7, 21, -4),
        arms=[(-73, 2, -16), (-94, 17, 9)],
        body=(2, -4, -1),
    )
    confetti(n, f, 1093, 46, 93)
    rail(
        w,
        f,
        [
            (1107, -0.242, 4.619, 7.838, 1.628, 3.814, -0.05, 51.272, 3.477),
            (1115, 1.078, 4.943, 6.553, 1.932, 3.862, -0.18, 49.045, 1.192),
            (1124, 2.214, 4.431, 5.732, 1.99, 4.126, -0.176, 46.429, -1.356),
            (1132, 2.717, 4.385, 4.886, 2.028, 4.448, -0.067, 44.117, -3.691),
            (1141, 2.848, 4.675, 5.363, 2.082, 4.312, -0.024, 44.947, -2.564),
            (1149, 2.194, 4.838, 6.527, 1.89, 4.011, -0.091, 47.891, 0.738),
        ],
    )
    kick(w, f, 1107, 0.078)
    bump(w, f, 1127, 1131, 1137, 0.059, -1.291)
    w.meta["base"] = 0.786
    return fromfinish(w)


def silver(f):
    w, n = finishset(f, "Only second" if f < 1185 else "Silver")
    look = sm(f, 1156, 1173)
    y = sm(f, 1173, 1186)
    point = sm(f, 1158, 1176)
    tilt = sm(f, 1174, 1192)
    blue = actor(
        n,
        "hero",
        -1.566,
        0.026,
        0,
        -3 + 46 * look,
        t=f / 30,
        mood="huh" if f < 1162 else "think" if f < 1187 else "ooh",
        head=(3 + 17 * y, 7 + 14 * look, -8 + 14 * y),
        body=(4 + 14 * look, -2 - 10 * y, 1.55 - 7 * look),
        arms=[(-49 + 13 * look, -6, -37 + 32 * y), (-78 + 9 * point, 9 + 14 * point, 14 + 9 * point)],
        legs=[(3, -2, -4), (-4, 1, 7)],
        blink=1161 < f < 1163,
        speak=speak(f, 30),
    )
    award(blue, 3, f)
    gran = actor(
        n,
        "gran",
        2.186,
        0.057,
        -0.448,
        -21 + 13 * y,
        t=f / 30,
        legwear=slippers(),
        specs=1,
        mood="pleased" if f < 1176 else "smug",
        head=(-6 + 9 * tilt, -11 + 21 * tilt, 8 - 14 * tilt),
        body=(-2, 8, 7 - 9 * tilt),
        arms=[(-8 - 5 * tilt, 4, -3), (-15 - 117 * tilt, 2, 7 + 12 * tilt)],
        legs=[(3, -2, -2), (-2, 4, 4)],
        blink=1181 < f < 1183,
    )
    award(gran, 2, f, 1 + 0.177 * pulse(f, 1183, 1187, 1194), 1186)
    if f < 1185:
        rail(
            w,
            f,
            [
                (1149, -0.456, 5.719, 6.113, -1.417, 3.816, 0.197, 46.469, 3.334),
                (1158, -1.773, 5.071, 7.142, -1.251, 3.901, 0.436, 49.874, -2.515),
                (1168, -0.887, 4.796, 10.972, 0.014, 3.698, 0.091, 63.192, -3.717),
                (1175, 0.834, 4.757, 10.394, 0.776, 3.767, -0.001, 60.361, -1.113),
                (1185, 1.364, 4.391, 6.718, 2.065, 3.412, 0.041, 49.51, 3.162),
            ],
        )
    else:
        rail(
            w,
            f,
            [
                (1185, 1.373, 3.861, 4.561, 2.209, 2.96, 0.021, 43.941, 5.866),
                (1189, 2.023, 3.683, 4.828, 2.226, 3.14, -0.093, 47.501, -2.304),
                (1197, 2.635, 4.036, 5.379, 2.206, 3.62, 0.02, 48.752, -2.83),
                (1204, 2.901, 4.167, 5.871, 2.171, 3.77, -0.102, 49.308, -3.358),
            ],
        )
        kick(w, f, 1185, 0.169)
    w.meta["base"] = 0.781 if f < 1185 else 0.808
    return fromfinish(w)


def empty(f):
    w = setstreet(f, "The missing PC" if f < 1218 else "Whose?", 0)
    n = w.root
    base = n.at(0, 0.176, -12.668)
    base.paste(prizepc(False))
    swivel = sm(f, 1206, 1217)
    who = actor(
        n,
        "hero",
        4.33 if f < 1218 else 1.566,
        0.031,
        -4.91,
        -167 * swivel + 171,
        t=f / 30,
        mood="huh" if f < 1214 else "gasp" if f < 1222 else "think",
        head=(3 - 26 * swivel, 14 - 38 * swivel, -9 + 16 * swivel),
        body=(5 + 5 * swivel, 8 - 11 * swivel, 3 - 4 * swivel),
        arms=[(-33 - 44 * swivel, 0, -15 - 29 * swivel), (-61 - 11 * swivel, 2, 19 + 7 * swivel)],
        speak=speak(f, 31) if f < 1214 else 0,
    )
    award(who, 3, f)
    actor(
        n,
        "gran",
        -3.428,
        0.057,
        -4.531,
        186,
        t=f / 30,
        mood="pleased",
        legwear=slippers(),
        specs=1,
        head=(3, -9, 4),
        arms=[(-7, 1, -7), (-45, 3, 7)],
    )
    a = pop(f, 1204, 1213, 1.67)
    if a > 0.001:
        b = base.at(-0.126, 4.127 + 0.172 * sin(0.29 * f), 0.333, rz=8 + 6 * sin(f * 0.32), s=a)
        for side in (-1, 1):
            word(b, 0.082 * side, 0.0, 0.049, 1.937, 2.623, "?", OCEAN, font="Anton-Regular.ttf", pad=0.001)
            word(b, 0, 0.082 * side, 0.05, 1.937, 2.623, "?", OCEAN, font="Anton-Regular.ttf", pad=0.001)
        word(b, 0, 0, 0.071, 1.934, 2.62, "?", "ffdd37", font="Anton-Regular.ttf", pad=0.001)
        star_sweep(b, f, 1209, 17, 1.16)
    rail(
        w,
        f,
        [
            (1204, -0.157, 6.359, -1.113, 0.115, 3.645, -10.471, 55.291, 3.173),
            (1211, 0.158, 5.622, -2.641, 0.102, 3.152, -10.833, 55.452, 1.585),
            (1219, -0.071, 4.417, -3.161, 0.057, 2.724, -11.616, 50.175, -1.687),
        ],
    )
    if f >= 1218:
        rail(
            w,
            f,
            [
                (1218, 0.226, 5.741, 1.457, 1.263, 3.994, -5.474, 55.221, 3.877),
                (1226, -0.367, 5.715, 1.126, 1.518, 4.117, -6.336, 55.641, -3.131),
                (1236, -0.129, 5.117, 0.681, 1.581, 4.164, -4.716, 47.857, 3.611),
            ],
        )
    w.meta["base"] = 0.808
    return w


def second(f):
    if f < 1149:
        return retort(f)
    if f < 1204:
        return silver(f)
    return empty(f)


def passenger(f):
    r = 986 + (f - 1255) * 0.177
    t = towtime(r)
    x, y, z = location(t)
    w = setstreet(f, "The stowaway" if f < 1284 else "Overtake", z + 16)
    n = w.root
    spectators(w, r, z + 16, 0.7)
    hero = sprint(n, t, 19)
    gx, gy, gz, gran = flier(n, r, hero, False)
    heel = gran["legs"][1].pos(*HEEL)
    release = sm(f, 1286, 1293)
    sail = sm(f, 1288, 1303)
    dashes = 0.154 * sin((f - 1255) * 0.337)
    sx, sy, sz = (
        heel[0] - 1.063 - 1.42 * sail,
        0.114 + 0.035 * cos(f * 0.418) + 3.142 * sail,
        heel[2] + 4.351 - 5.571 * sail,
    )
    p = n.at(sx, sy, sz, ry=169 + 13 * release + 5 * dashes, rx=-6 - 27 * sail, rz=-4 + 8 * sail, s=0.828)
    tow = snail(
        p,
        f / 30,
        mood="smile" if f < 1271 else "smug" if f < 1288 else "wink",
        head=52 - 16 * release,
        speed=0.96,
        blink=1281.5 < f < 1283,
    )
    b = tow.pos()
    # The tow runs all the way from the front of the second passenger to the slipper.
    if f < 1293:
        a = v(*lerp(heel, b, release))
        hookline(n, a, b, scale=0.48, width=1.881, slack=0.076 * hang(f, 1286, 7))
        sparkle(n.at(*a, ry=-88), (f - 1274) / 9, 0.264)
    if f > 1286:
        star_sweep(n.at(*heel, ry=-72), f, 1286, 13, 0.44)
        chips(n, (sx, 0.047, sz + 0.334), f - 1288, MUSTARD, r=0.677, count=16)
    gust(n, sx, sy, sz, r, direction=180, travel=0.91, amt=0.842, col="ffcb3c", scale=0.349)
    if f < 1284:
        rail(
            w,
            f,
            [
                (1255, -3.776, 1.803, -5.414, 0.251, 1.013, 0.057, 54.496, -2.323),
                (1261, -2.949, 1.053, -3.932, 0.091, 0.741, 0.064, 49.781, -4.162),
                (1265, -3.916, 0.927, -1.54, -0.121, 0.189, 0.272, 50.922, -4.619),
                (1271, -5.812, 5.291, -6.137, -1.047, 0.195, 2.025, 58.648, -8.166),
                (1277, -5.787, 5.237, -5.647, -1.226, 0.267, 2.029, 56.645, -9.571),
                (1284, -5.612, 4.597, -5.238, -1.345, 0.128, 2.26, 56.551, -10.136),
            ],
        )
        shift(w, *heel)
        if f <= 1271:
            w.meta["shutter"] = 0.171
        kick(w, f, 1272, 0.084)
        circle(w, "Catch", f, 1259, 24, 1.12)
    else:
        rail(
            w,
            f,
            [
                (1284, -3.314, 1.916, -3.786, -0.126, 0.947, -0.318, 47.864, 4.393),
                (1290, -2.73, 1.251, -3.359, -0.064, 0.981, -0.392, 46.363, 1.933),
                (1296, -1.969, 1.183, -3.128, -0.149, 1.127, -0.531, 48.911, -3.73),
                (1301, -1.658, 1.465, -2.756, -0.207, 1.233, -0.446, 46.241, -4.151),
            ],
        )
        shift(w, sx, sy, sz)
        kick(w, f, 1286, 0.093)
        w.meta["shutter"] = 0.122
    w.meta["base"] = 0.79
    return tagged(w)


def champion(f):
    if f >= 1343:
        from opening import record

        w = record(f - 1350)
        w.scene = "Still running"
        match = 1 - sm(f, 1343, 1350)
        w.eye = v(*w.eye) + v(-0.756, -0.216, -2.04) * match
        w.roll += 10.631 * match
        w.fov *= 1 - 0.142 * match
        w.meta["shutter"] = 0.217
        return w
    w = World()
    w.scene = "Winner"
    n = w.root
    room(w, 198, keys="face", closetTime=0)
    # His opponent is home already, standing right on the keyboard.
    click = pulse(f, 1314, 1316, 1320)
    finish = sm(f, 1327, 1338)
    nod = sin((f - 1301) * 0.349)
    b = n.at(
        -0.313 + 0.064 * nod,
        2.92 + 0.017 * nod - 0.051 * click,
        1.671 + 0.023 * nod,
        ry=48.2 - 7.45 * finish - 3.41 * nod,
        rz=2.406 - 2.117 * nod,
        rx=0.437 + 4 * click + 2.84 * nod,
        s=1.259,
    )
    snail(
        b,
        f / 30,
        mood="smug" if f < 1320 else "wink" if f < 1336 else "smile",
        head=-36 + 6 * nod - 4 * finish,
        cans=True,
        medal=True,
        blink=1314 < f < 1315.56,
        speed=0.18,
    )
    sparkle(b.at(0.148, 0.486, 1.322, ry=-44), (f - 1304) / 10, 0.174)
    sparkle(b.at(0.347, 1.44, 0.997, ry=-37), (f - 1332) / 9, 0.141)
    rail(
        w,
        f,
        [
            (1301, -0.48, 4.811, 8.925, 0.061, 4.411, 2.014, 50.746, 2.976),
            (1306, 0.863, 4.815, 8.341, 0.031, 4.386, 1.888, 52.813, -3.094),
            (1314, 1.73, 4.937, 8.232, 0.011, 4.387, 1.912, 52.715, 1.476),
            (1321, 1.161, 4.551, 7.986, -0.01, 4.416, 2.185, 53.617, -2.322),
            (1333, 0.176, 4.587, 8.054, -0.074, 4.448, 2.115, 52.797, -1.318),
            (1343, -0.229, 4.875, 8.179, -0.092, 4.412, 2.116, 51.727, 2.254),
        ],
    )
    kick(w, f, 1301, 0.125)
    kick(w, f, 1317, 0.088)
    # The brand plane floats at a fixed distance in front of this camera.
    view = Node(w, np.linalg.inv(look(w.eye, w.aim, roll=w.roll)))
    height = 5.0 * math.tan(radians(w.fov / 2))
    wide = height * 0.5625 * (0.622 + 0.154 * pop(f, 1301, 1308, 0.577))
    badge = view.at(0, height * (0.301 + 0.006 * nod), -2.5, rz=-2 + nod)
    badge.tile(0, 0, 0, wide, 0.19 * wide, brand(), "panel")
    w.meta["base"] = 0.819
    return w
