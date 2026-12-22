"""Cross the surface of the hero's display and cut on the game actions."""

from street import *
from room import room


def desk(f):
    w = World()
    n = w.root
    if f < 197:
        w.scene = "I play"
        room(w, 196, keys="face", closetTime=0)
        h = pulse(f, 186, 191, 197)
        plays(
            n,
            "hero",
            f,
            body=(4.21 + 5.25 * h, 1.35, -3.49),
            head=(4 - 5 * h, -7 + 8 * h, 5 - 9 * h),
            mood="proud",
            typing=1.786,
            faceframe=speak(f, 4),
        )
        w.dolly(
            (f - 187) / 10,
            (-2.307, 4.994, 6.927, -0.156, 3.664, 0.542, 47.62, -3.6),
            (-1.217, 4.369, 5.679, -0.099, 3.598, 0.792, 51.25, 2.721),
            0.36,
        )
        kick(w, f, 191, 0.097)
        w.meta["base"] = 0.782
        return w
    w.scene = "Gameplay"
    room(w, 198, keys="all", closetTime=0)
    w.meta["clip"] = ("Slide", max(0, int((f - 197) * 0.488)))
    w.meta["videoFlux"] = 0.94 + 0.026 * sm(f, 219, 226)
    u = pop(f, 196, 200, 0.5) * (1 - sm(f, 213, 221))
    if u > 0.0:
        q = n.at(0, 5.053 + 0.162 * u, 5.056, ry=180, s=u)
        q.tile(0, 0, 0, 3.712, 0.710, brand(), "panel")
    plays(
        n,
        "hero",
        f,
        head=(6.1 - 4.1 * sm(f, 198, 220), 3, 3.7 * sin(0.245 * f)),
        body=(7.09, 1.11, 2.35),
        mood="proud",
        typing=1.36,
    )
    rail(
        w,
        f,
        [
            (197, -3.716, 6.723, -3.239, 0, 4.462, 4.036, 56.263, -4.41),
            (202, -2.841, 6.172, -2.564, -0.139, 4.473, 4.792, 55.64, 1.611),
            (210, -1.983, 5.813, -2.162, -0.115, 4.477, 4.885, 55.138, 2.213),
            (215, -1.552, 5.596, -1.417, -0.033, 4.517, 4.928, 54.715, 0.638),
            (220, -1.071, 5.264, 0.627, -0.014, 4.601, 5.03, 53.102, -1.639),
            (224, -0.208, 4.779, 2.046, 0.003, 4.637, 5.066, 53.713, -0.773),
            (226, 0, 4.648, 2.209, 0, 4.646, 5.082, 54.38, 0.0),
        ],
    )
    kick(w, f, 199, 0.078)
    n.mark("Gameplay logo", (0, 5.20, 5.05), 0.752, "prop")
    w.meta["base"] = 0.746
    return w


def play(f):
    w = World()
    n = w.root
    if f < 262:
        name = "Slide"
        frame = round(14 + 2 * (f - 226))
        roll = -2.56 * pulse(f, 226, 240, 262)
        scale = 1.0 + 0.041 * pulse(f, 230, 242, 259)
    elif f < 289:
        name = "Wall"
        frame = round(34 + 3 * (f - 262))
        roll = 2.2 - 5 * sm(f, 262, 286)
        scale = 1.026 + 0.036 * pulse(f, 265, 280, 289)
    else:
        name = "Hook"
        frame = round(24 + 2 * (f - 289))
        roll = 2.5 * pulse(f, 289, 306, 321) - 1.96 * pulse(f, 315, 329, 345)
        scale = 1.0 + 0.035 * pulse(f, 289, 306, 325) + 0.042 * pulse(f, 319, 333, 345)
    w.meta["clip"] = (name, frame)
    w.scene = name
    w.meta["videoFlux"] = 0.962
    w.meta["base"] = 0.806 if name == "Slide" else 0.791
    h = 2.97
    n.tile(0, 0, 0, h * 16 / 9, h, 0, "screen")
    d = h / (2 * math.tan(radians(27.15)) * scale * (1 + 0.012 * abs(roll)))
    w.camera((0, 0, d), (0, 0, 0), 54.25, roll)
    if f < 262:
        bump(w, f, 257, 260, 262, 0.065)
    if f >= 289:
        bump(w, f, 292, 294, 298, 0.026)
        bump(w, f, 327, 329, 334, 0.024)
    return w


def frame(f):
    return desk(f) if f < 226 else play(f)
