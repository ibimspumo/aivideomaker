"""Adult graphic-novel cast. The face is drawn in angular UV space on a sculpted mesh."""

from functools import lru_cache
from math import cos, sin, pi

import numpy as np
from PIL import Image, ImageDraw, ImageColor

from drama_cast import sample, hand
from engine.scene import grid, lathe, pulse, tube, path4


@lru_cache(maxsize=1)
def sculpt():
    # The jaw sits forward of the neck. Displace the bridge and tip of the nose,
    # then calculate actual normals for the moving key and practical lights.
    y, a = np.meshgrid(np.linspace(-0.224, 0.226, 68), np.linspace(-pi, pi, 125), indexing="ij")
    profile = [-0.224, -0.213, -0.18, -0.13, -0.07, 0, 0.085, 0.15, 0.19, 0.218, 0.226]
    width = np.interp(y, profile, [0.023, 0.064, 0.108, 0.142, 0.16, 0.164, 0.165, 0.15, 0.116, 0.052, 0.002])
    depth = np.interp(y, profile, [0.04, 0.086, 0.129, 0.15, 0.177, 0.18, 0.181, 0.159, 0.124, 0.058, 0.005])
    center = np.interp(y, profile, [0.092, 0.075, 0.042, 0.024, 0, 0, -0.004, -0.009, -0.012, -0.01, -0.01])
    tip = np.exp(-(((y + 0.065) / 0.023) ** 2) - (a / 0.168) ** 2)
    bridge = np.exp(-(((y + 0.028) / 0.056) ** 2) - (a / 0.115) ** 2)
    sockets = np.exp(-(((y - 0.002) / 0.036) ** 2) - ((abs(a) - 0.448) / 0.31) ** 2)
    points = np.stack(
        (width * np.sin(a), y, center + depth * np.cos(a) + 0.033 * tip + 0.028 * bridge - 0.009 * sockets),
        axis=-1,
    )
    normals = np.cross(np.gradient(points, axis=1), np.gradient(points, axis=0))
    normals /= np.maximum(1e-8, np.linalg.norm(normals, axis=-1, keepdims=True))
    grid("adult_face", np.dstack((points, normals, 0.5 + a / pi, (y + 0.25) * 2)))
    lathe(
        "field_jacket",
        [
            (0.922, 0),
            (0.924, 0.305),
            (0.957, 0.311),
            (1.23, 0.267),
            (1.44, 0.264),
            (1.665, 0.314),
            (1.742, 0.329),
            (1.806, 0.249),
            (1.856, 0.119),
            (1.85, 0),
        ],
        36,
    )
    lathe(
        "trouser",
        [
            (0.075, 0),
            (0.081, 0.088),
            (0.16, 0.103),
            (0.185, 0.091),
            (0.37, 0.082),
            (0.545, 0.089),
            (0.556, 0.097),
            (0.757, 0.108),
            (0.95, 0.113),
            (1.03, 0.095),
            (1.04, 0),
        ],
        24,
    )
    tube(
        "side_fringe",
        path4(
            (-0.133, 0.043, 0.068), (-0.105, 0.244, 0.124), (0.076, 0.097, 0.204), (0.145, 0.079, 0.114), 18
        ),
        np.array(
            [
                0.008,
                0.04,
                0.055,
                0.057,
                0.055,
                0.052,
                0.049,
                0.043,
                0.039,
                0.037,
                0.036,
                0.034,
                0.029,
                0.026,
                0.021,
                0.015,
                0.008,
                0.001,
            ]
        ),
        14,
        ratio=0.64,
    )
    tube(
        "loose_hair",
        path4((0.063, 0.15, 0.122), (0.188, 0.112, 0.127), (0.123, -0.07, 0.146), (0.149, -0.156, 0.124), 22),
        np.linspace(0.038, 0.001, 22),
        12,
        ratio=0.65,
    )


def ink_face(spec, gaze, tension, blink, talk):
    skin = ImageColor.getrgb("#" + spec["skin"])

    def shade(k):
        return tuple(min(255, int(c * k)) for c in skin)

    im = Image.new("RGBA", (512, 512), skin)
    d = ImageDraw.Draw(im)
    dark = "#291c21"
    female = spec["style"] == "bob"
    # Side planes, under-eye folds, angular eyebrows and almond-shaped lids.
    for sign in (-1, 1):

        def path(points):
            return [(256 + x * sign, y) for x, y in points]

        d.polygon(
            path([(211, 125), (256, 144), (256, 512), (97, 512), (182, 367), (148, 313), (193, 270)]),
            shade(0.81),
        )
        d.polygon(path([(132, 289), (175, 266), (160, 319), (108, 350)]), shade(0.91))
        d.polygon(path([(24, 238), (105, 208), (138, 219), (107, 269), (47, 268)]), shade(0.77))
        d.line(path([(37, 283), (69, 290), (103, 281)]), shade(0.69), 3)
        opening = (1 - blink) * (1 + 0.36 * tension)

        def lid(points):
            return path([(x, 257 + (y - 257) * opening) for x, y in points])

        top = lid([(26, 262), (41, 248), (65, 241), (87, 241), (112, 248), (122, 246)])
        bottom = lid([(112, 250), (99, 263), (80, 271), (57, 272), (38, 266), (26, 262)])
        if opening > 0.09:
            mask = Image.new("L", im.size)
            ImageDraw.Draw(mask).polygon(top + bottom, 255)
            white = Image.new("RGBA", im.size, "#ece4d3")
            brush = ImageDraw.Draw(white)
            x = 256 + sign * 72 + gaze * 14
            for radius, color in [(20, dark), (16, "#" + spec["eyes"]), (10, "#13131a")]:
                brush.ellipse((x - radius, 254 - radius, x + radius, 254 + radius), fill=color)
            brush.ellipse((x - 8, 246, x - 3, 251), "#ece8d6")
            im.paste(white, (0, 0), mask)
        d.line(top, dark, 6 if female else 5, joint="curve")
        d.line(bottom[1:5], shade(0.48), 2)
        lift = 17 * tension
        d.polygon(
            path(
                [
                    (22, 222 - lift),
                    (25, 208 - lift),
                    (90, 193 + lift * 0.28),
                    (133, 211),
                    (90, 207 + lift * 0.25),
                    (39, 225 - lift),
                ]
            ),
            "#" + spec["hair"],
        )
        if not female:
            d.line(path([(43, 193 - lift), (63, 182 - lift)]), shade(0.73), 2)
            d.line(path([(42, 331), (57, 345), (68, 373)]), shade(0.7), 3)
    if not female:
        d.polygon(
            [
                (0, 298),
                (90, 342),
                (171, 391),
                (210, 406),
                (300, 406),
                (411, 352),
                (512, 287),
                (512, 512),
                (0, 512),
            ],
            shade(0.68),
        )
        for i in range(120):
            x = 111 + ((i * 101) % 291)
            y = 414 + (i * 11) % 59 - abs(256 - x) * 0.24
            d.line([(x, y), (x + 1, y + 4)], shade(0.53), 1)
        # Repeated scar is the identifying cue of the double.
        d.line([(106, 192), (141, 228), (154, 265), (169, 295)], shade(0.65), 5)
        d.line([(109, 193), (144, 227), (157, 265), (172, 295)], shade(1.13), 3)
    d.polygon([(254, 253), (235, 318), (245, 330), (278, 322), (255, 318)], shade(0.76))
    d.line([(235, 324), (249, 329), (260, 330), (274, 325)], shade(0.45), 3)
    d.line([(248, 309), (255, 310)], shade(1.16), 4)
    gap = 2 + tension * 4 + talk * 19
    size = 52 - 8 * talk
    d.polygon(
        [(256 - size, 384), (237, 372), (256, 374), (271, 372), (256 + size, 384), (256, 388 + gap)],
        "#8e413d" if female else shade(0.72),
    )
    d.polygon(
        [(256 - size, 384), (239, 379), (272, 379), (256 + size, 384), (270, 380 + gap), (238, 380 + gap)],
        dark,
    )
    if gap > 12:
        d.line([(234, 382), (277, 382)], "#d5cabc", 4)
    d.line([(241, 396 + gap), (269, 396 + gap)], shade(0.65), 3)
    return np.ascontiguousarray(np.asarray(im)[::-1])


def actor(root, spec, t, speaking, index):
    sculpt()
    female = spec["style"] == "bob"
    skin, hair, coat, accent = (spec[k] for k in ("skin", "hair", "coat", "accent"))
    yaw, pitch, roll, gaze, tension, lift = sample(spec["pose"], t)
    phase = 2.84 * t + index * 0.93
    n = root.at(*spec["position"], ry=spec["yaw"], s=0.966 if female else 1)
    for s in (-1, 1):
        leg = n.at(0.123 * s, 0, 0, ry=9 * s)
        leg.at(s=(1, 1, 1.08)).mesh("trouser", "242932", "fabric")
        leg.box(0, 0.084, 0.056, 0.195, 0.162, 0.369, "201d21", "rubber", r=0.068)
        leg.box(0, 0.023, 0.058, 0.2, 0.043, 0.384, "13151a", "rubber", r=0.018)
    body = n.at(0, 1.32 + 0.006 * sin(phase), 0, ry=0.42 * yaw, rz=0.14 * roll).at(0, -1.32, 0)
    body.at(s=(0.88 if female else 1, 1, 0.62)).mesh("field_jacket", coat, "fabric")
    body.cyl(0, 1.914, 0, 0.174, 0.307, skin, "skin")
    body.cyl(0, 1.828, 0, 0.26, 0.159, accent, "cloth")
    for lo, hi, z0, z1 in (
        (0.95, 1.23, 0.194, 0.169),
        (1.23, 1.44, 0.169, 0.168),
        (1.44, 1.665, 0.168, 0.2),
        (1.665, 1.738, 0.2, 0.208),
    ):
        body.line((0, lo, z0), (0, hi, z1), 0.012, accent, "cloth")
    body.box(0, 1.62, 0.206, 0.025, 0.048, 0.012, "b8b2a1", "steel", r=0.004)
    for s in (-1, 1):
        body.box(s * 0.094, 1.735, 0.181, 0.104, 0.239, 0.045, coat, "cloth", rz=-s * 29)
        body.box(s * 0.13, 1.29, 0.153, 0.14, 0.026, 0.025, accent, "cloth", rz=17 * s, ry=s * 25)
        shoulder = body.at(s * (0.251 if female else 0.291), 1.71, 0, rx=-3, rz=s * (3 + 3 * lift))
        shoulder.ball(0, -0.129, 0, 0.188, 0.46, 0.206, coat, "cloth")
        shoulder.cyl(0, -0.234, 0, 0.167, 0.34, coat, "fabric")
        elbow = shoulder.at(
            0, -0.375, 0, rx=-12 - 66 * lift if s == (-1 if female else 1) else -10, rz=-s * (5 + 19 * lift)
        )
        elbow.ball(0, -0.124, 0, 0.162, 0.442, 0.166, coat, "fabric")
        elbow.cyl(0, -0.307, 0, 0.139, 0.083, accent, "cloth")
        hand(elbow.at(0, -0.404, 0, rz=180, ry=s * 75, s=(s * 0.79, 0.79, 0.79)), skin)
    if not female:
        body.box(-0.151, 1.603, 0.184, 0.128, 0.073, 0.018, "b5b4ab", "cloth", ry=-13)
        body.box(-0.146, 1.614, 0.194, 0.089, 0.012, 0.008, "233144", "rubber", ry=-13)
    head = body.at(0, 1.941, 0, ry=yaw * 0.58, rx=pitch + 0.51 * sin(phase), rz=roll * 0.5).at(
        0, 0.211, 0.024, s=(0.96 if female else 1, 1, 1)
    )
    blink = pulse((t + index * 0.46) % 3.52, 0.83, 0.891, 0.963)
    talk = speaking * (0.48 + 0.38 * cos(t * 25) + 0.14 * sin(t * 16))
    layer = 15 - index
    root.world.meta.setdefault("dynamic_tiles", {})[layer] = ink_face(spec, gaze, tension, blink, talk)
    head.mesh("adult_face", skin, "face", tex=layer)
    for s in (-1, 1):
        head.ball(0.161 * s, -0.024, -0.003, 0.06, 0.12, 0.064, skin, "skin")
        if female:
            head.cyl(s * 0.168, -0.072, 0.022, 0.021, 0.022, "bcaa76", "brass", rx=90)
            head.ball(0.153 * s, -0.012, -0.044, 0.117, 0.465, 0.271, hair, "hair", rz=4 * s)
        else:
            head.box(0.149 * s, 0.055, 0.028, 0.039, 0.127, 0.097, hair, "hair", ry=24 * s, r=0.018)
    head.ball(0, 0.057, -0.085, 0.367, 0.386, 0.288, hair, "hair")
    head.ball(0.006, 0.151, -0.009, 0.346, 0.194, 0.358, hair, "hair", rz=6)
    if female:
        head.ball(0, -0.077, -0.129, 0.385, 0.48, 0.221, hair, "hair")
        head.at(s=(-1, 1, 1)).mesh("loose_hair", hair, "hair")
        head.at(ry=9).mesh("loose_hair", hair, "hair")
        head.at(ry=-10, rz=-4).mesh("side_fringe", hair, "hair")
    else:
        for j in range(4):
            head.at(0.005 * j, 0.013 * j, -0.013 * j, rz=7 - j * 4, s=(0.984, 1, 1.102)).mesh(
                "side_fringe", hair, "hair"
            )
