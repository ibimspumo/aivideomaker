"""Original articulated actors. Positions in metres, pose angles in degrees."""

import itertools
from functools import lru_cache
from math import cos, sin

from engine.scene import lathe, lerp, path4, pulse, sm, tube

INK = "24152b"


@lru_cache(maxsize=1)
def sculpt():
    lathe(
        "drama_face",
        [
            (-0.44, 0),
            (-0.43, 0.11),
            (-0.39, 0.21),
            (-0.32, 0.30),
            (-0.23, 0.365),
            (-0.14, 0.405),
            (-0.05, 0.418),
            (0.12, 0.426),
            (0.23, 0.405),
            (0.33, 0.36),
            (0.40, 0.27),
            (0.454, 0.14),
            (0.47, 0),
        ],
        56,
    )
    lathe(
        "drama_coat",
        [
            (0.72, 0),
            (0.72, 0.29),
            (0.74, 0.34),
            (0.82, 0.37),
            (1.01, 0.335),
            (1.24, 0.38),
            (1.32, 0.365),
            (1.39, 0.30),
            (1.46, 0.14),
            (1.46, 0),
        ],
        40,
    )
    tube(
        "drama_brow",
        path4((-0.1, 0, 0), (-0.05, 0.045, 0.01), (0.03, 0.04, 0.01), (0.115, -0.01, -0.018), 9),
        [0.003, 0.014, 0.022, 0.024, 0.024, 0.022, 0.018, 0.013, 0.001],
        10,
    )
    tube(
        "drama_lock",
        path4((0, 0.03, 0), (0.135, -0.05, 0.07), (0.05, -0.2, 0.08), (-0.04, -0.24, 0.06), 12),
        [0.03, 0.062, 0.08, 0.081, 0.08, 0.077, 0.07, 0.06, 0.045, 0.031, 0.019, 0.001],
        12,
    )


def sample(keys, t):
    for a, b in itertools.pairwise(keys):
        if t < b[0]:
            return lerp(a[1:], b[1:], sm(t, a[0], b[0]))
    return keys[-1][1:]


def face(n, actor, look, alarm, blink, talk):
    skin, hair, accent = actor["skin"], actor["hair"], actor["accent"]
    buns = actor["style"] == "buns"
    n.at(s=(1, 1, 0.92)).mesh("drama_face", skin, "skin")
    n.ball(0, 0.12, -0.125, 0.91, 0.86, 0.73, hair, "hair")
    for side in (-1, 1):
        ear = n.at(0.415 * side, -0.076, 0, ry=side * 28)
        ear.ball(0, 0, 0, 0.145, 0.204, 0.10, skin, "skin")
        ear.ball(0, 0, 0.047, 0.067, 0.12, 0.027, "a74937", "skin")
        if buns:
            ear.hoop(0, -0.13, 0.046, 0.069, "ffc774", "brass", k="fat")
            n.ball(0.34 * side, 0.402, -0.13, 0.407, 0.402, 0.414, hair, "hair")
            n.ball(0.303 * side, 0.322, -0.07, 0.32, 0.14, 0.358, accent, "silk", rz=side * 32)
            n.ball(0.23 * side, 0.318, 0.212, 0.49, 0.284, 0.306, hair, "hair", rz=-side * 36)
            n.at(0.364 * side, 0.228, 0.19, ry=side * 30, s=(side * 0.9, 1.22, 1)).mesh(
                "drama_lock", hair, "hair"
            )
        else:
            n.ball(0.35 * side, 0.137, 0.131, 0.154, 0.34, 0.274, hair, "hair", rz=side * 9)
        eye = n.at(side * 0.168, -0.036, 0.343, ry=side * 19)
        opening = (1 - blink) * (0.205 + 0.04 * alarm)
        if opening > 0.028:
            eye.ball(0, 0, 0, 0.243, opening, 0.103, "fff4de", "eye")
            iris = eye.at(0.034 * look, 0.006, 0.045, s=(1, 1 - blink, 1))
            for z, d, color in [(0, 0.158, INK), (0.006, 0.14, actor["eyes"]), (0.014, 0.099, "100d21")]:
                iris.ball(0, 0, z, d, d * 1.07, 0.028, color, "eye")
            iris.ball(-0.028, 0.038, 0.034, 0.039, 0.039, 0.012, "fffcf4", "lit")
            iris.ball(0.034, -0.029, 0.028, 0.014, 0.014, 0.009, "ffffff", "lit")
        eye.at(0, opening * 0.42 - 0.012, 0.023, s=(1.19, 0.62, 1)).mesh("drama_brow", INK)
        eye.at(0, 0.143 + alarm * 0.048, 0.014, rz=side * (8 - alarm * 27), s=(side, 1, 1)).mesh(
            "drama_brow", hair, "hair"
        )
        for i in range(3):
            eye.ball(
                side * (0.032 + i * 0.037),
                -0.138 + 0.013 * (i % 2),
                -0.019 - i * 0.011,
                0.017,
                0.014,
                0.017,
                "9c4632",
                "skin",
            )
    n.ball(0, -0.147, 0.368, 0.098, 0.08, 0.094, skin, "skin")
    mouth = n.at(0, -0.272, 0.319, rx=27)
    gape = 0.027 + 0.065 * alarm + 0.095 * talk
    mouth.ball(0, 0, 0, 0.16 - 0.042 * alarm, gape, 0.052, "451529", "rubber")
    if gape > 0.072:
        mouth.ball(0, -0.17 * gape, 0.021, 0.073, 0.288 * gape, 0.016, "ff8582", "skin")
        mouth.ball(0, 0.21 * gape, 0.022, 0.079, 0.16 * gape, 0.01, "fff0d4", "eye")
    if not buns:
        # Distinctive bandage and a peaked, stitched cap.
        n.box(-0.243, -0.188, 0.286, 0.132, 0.05, 0.014, "ffdfaa", "cloth", rx=17, ry=-37, rz=19)
        hat = n.at(0, 0.224, 0, rz=-8)
        hat.ball(0, 0.111, -0.02, 0.961, 0.56, 0.907, actor["coat"], "fabric")
        hat.cyl(0, 0.016, -0.008, 0.948, 0.104, actor["coat"], "fabric", d=0.904)
        hat.ball(0, -0.022, 0.324, 0.856, 0.071, 0.623, actor["coat"], "cloth", rx=-6)
        hat.ball(0, 0.392, -0.021, 0.109, 0.073, 0.109, accent, "cloth")
        hat.cyl(0, 0.125, 0.429, 0.193, 0.033, accent, "rubber", rx=76)
        hat.box(0, 0.13, 0.453, 0.083, 0.083, 0.011, actor["coat"], rx=-14, rz=45)
        for i in range(3):
            hat.at(-0.274 + i * 0.113, -0.018, 0.337, rz=-13 + i * 11, s=0.58).mesh(
                "drama_lock", hair, "hair"
            )


def hand(n, skin):
    n.ball(0, 0, 0, 0.159, 0.19, 0.107, skin, "skin")
    for i, length in enumerate((0.112, 0.14, 0.124, 0.092)):
        n.ball(
            (i - 1.5) * 0.037,
            0.058 + length * 0.39,
            0,
            0.043,
            length,
            0.052,
            skin,
            "skin",
            rz=(1.5 - i) * 6,
        )
    n.ball(-0.082, 0.01, 0, 0.065, 0.128, 0.075, skin, "skin", rz=35)


def actor(root, spec, t, speaking, offset):
    sculpt()
    skin, coat, accent = spec["skin"], spec["coat"], spec["accent"]
    yaw, pitch, roll, look, alarm, wave = sample(spec["pose"], t)
    phase = t * 4 + offset
    n = root.at(*spec["position"], ry=spec["yaw"])
    for s in (-1, 1):
        leg = n.at(s * 0.164, 0, 0, ry=s * 9)
        leg.cyl(0, 0.485, 0, 0.25, 0.75, "253149", "fabric", k="pot")
        leg.ball(0, 0.118, 0.056, 0.28, 0.225, 0.449, coat, "cloth")
        leg.cyl(0, 0.05, 0.058, 0.287, 0.10, "ffeac9", "rubber", d=0.467)
    body = n.at(y=0.013 * sin(phase), ry=yaw * 0.23, rz=roll * 0.21)
    body.at(s=(1, 1, 0.71)).mesh("drama_coat", coat, "fabric")
    body.cyl(0, 1.49, 0, 0.26, 0.32, skin, "skin")
    body.cyl(0, 1.425, 0, 0.475, 0.138, accent, "cloth", d=0.435)
    body.box(0, 1.057, 0.258, 0.032, 0.65, 0.025, accent, "cloth")
    body.box(0, 1.314, 0.278, 0.059, 0.101, 0.018, "ffce7b", "brass")
    body.cyl(-0.196, 1.21, 0.235, 0.129, 0.028, accent, "silk", rx=90, ry=-20)
    body.cyl(-0.196, 1.21, 0.25, 0.072, 0.029, coat, "silk", rx=90, ry=-20)
    for s in (-1, 1):
        lift = wave if s == (1 if spec["style"] == "cap" else -1) else 0.02
        shoulder = body.at(s * 0.344, 1.302, 0, rx=-10 - 24 * lift, rz=s * (11 + 27 * lift))
        shoulder.ball(0, -0.127, 0, 0.238, 0.472, 0.251, coat, "fabric")
        shoulder.cyl(0, -0.257, 0, 0.213, 0.058, accent, "cloth")
        elbow = shoulder.at(0, -0.318, 0, rx=-14 - 113 * lift, rz=-s * 17 * lift)
        elbow.ball(0, -0.108, 0, 0.198, 0.426, 0.208, coat, "fabric")
        elbow.cyl(0, -0.272, 0, 0.17, 0.086, accent, "cloth")
        hand(elbow.at(0, -0.382, 0, rz=180, ry=s * 33, s=(s, 1, 1)), skin)
    head = body.at(0, 1.56, 0, ry=0.77 * yaw, rx=pitch + sin(phase) * 1.5, rz=roll).at(0, 0.405, 0.022)
    blink = pulse((t + offset) % 2.61, 0.79, 0.862, 0.95)
    talk = (0.5 + 0.5 * cos(t * 26)) * speaking
    face(head, spec, look, alarm, blink, talk)
