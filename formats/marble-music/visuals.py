"""The music wall. Geometry and lighting are independent of any character rig."""

import math
from functools import lru_cache

import numpy as np
from PIL import Image, ImageDraw, ImageFont

from engine.scene import World, blend, clamp, grid, lathe, tube
from engine.device import HERE
from track import RADIUS, WIRE, Track, rails

COLORS = ("ff7346", "ff386d", "fa4cff", "9260ff", "357dff", "2be5ff", "21fba2", "ffcf42")
GOLD, STEEL, DARK = "e9ad67", "bacadd", "222739"


def create_meshes():
    # Separate tangent-continuous shells for the enamel and the two metallic inlays.
    for i, (start, end) in enumerate(zip((-1, -0.38, -0.29, 0.29, 0.38), (-0.38, -0.29, 0.29, 0.38, 1))):
        rows = []
        for angle in np.linspace(math.asin(start), math.asin(end), 19):
            row = []
            for phi in np.linspace(0, math.tau, 73):
                n = (math.cos(angle) * math.sin(phi), math.sin(angle), math.cos(angle) * math.cos(phi))
                row.append([*n, *n, phi / math.tau, angle])
            rows.append(row)
        grid("shell" + str(i), rows)
    lathe(
        "pipe",
        [
            (-0.5, 0.4),
            (-0.5, 0.48),
            (-0.49, 0.5),
            (0.49, 0.5),
            (0.5, 0.485),
            (0.5, 0.41),
            (0.49, 0.4),
            (-0.49, 0.4),
            (-0.5, 0.4),
        ],
        48,
    )


def marble(root, point, t, spin):
    ball = root.at(*point, rz=spin, ry=18 * math.sin(3 * t), rx=22, s=RADIUS)
    for i, (paint, finish) in enumerate(
        (
            ("ee214c", "plastic_gloss"),
            ("ffbd51", "brass"),
            ("fff7de", "ceramic"),
            ("ffbd51", "brass"),
            ("ee214c", "plastic_gloss"),
        )
    ):
        ball.mesh("shell" + str(i), paint, finish)


def rail_mesh(a, b):
    prop = World()
    node = prop.root
    left, right = np.array(list(rails(a, b))).reshape(2, -1, 3)
    for i, path in enumerate([left, right]):
        key = f"rail-{a.section}-{i}"
        tube(key, path, [WIRE] * len(path), 12, front=(0, 1, 0))
        node.mesh(key, STEEL, "steel")
    for j in range(1, len(left), 5):
        node.line(left[j] - (0, 0.054, 0), right[j] - (0, 0.054, 0), 0.068, GOLD, "brass")
        if j in (6, 21, 36):
            x, y, z = (left[j] + right[j]) / 2
            node.cyl(x, y - 0.07, (z - 2.25) / 2, 0.072, z + 2.25, GOLD, "brass", rx=90)
            node.cyl(x, y - 0.07, -2.16, 0.25, 0.15, DARK, "metal", rx=90)
    return prop.finish()


def pad_color(pad):
    return COLORS[(pad.index + 3 * pad.section) % len(COLORS)]


def instrument(node, pad, kind, t):
    dt = t - pad.time
    active = dt >= -0.00001
    pulse = math.exp(-3.3 * dt) if active else 0
    hue = pad_color(pad)
    paint = blend("3d4558", hue, 0.16) if not active else blend(hue, "ffffff", 0.03 + pulse * 0.15)
    finish = "lit" if active else "metal"
    base = node.at(pad.x, pad.y, 0)
    # A damped one-sided recoil. At the note boundary the top is exactly y=0.
    flex = 0.105 * math.sin(23 * max(0, dt)) * math.exp(-10 * max(0, dt))
    cap = base.at(y=-flex)
    extension = 0.72 + 0.023 * max(-12, min(12, 75 - pad.note))
    z = (extension - 1.42) * 0.5
    base.cyl(0, -0.34, -2.18, 0.54, 0.12, "242c40", "metal", rx=90)
    base.cyl(0, -0.34, -1.78, 0.14, 0.95, STEEL, "steel", rx=90)
    if kind == "marimba":
        cap.box(0, -0.22, z, 0.79, 0.27, extension + 1.4, DARK, "metal", r=0.085)
        cap.box(0, -0.095, z, 0.84, 0.19, extension + 1.43, paint, finish, r=0.071)
        cap.box(0, -0.22, z, 0.8, 0.038, extension + 1.43, GOLD, "brass", r=0.015)
        for side in (-1, 1):
            cap.cyl(side * 0.25, -0.01, extension - 0.13, 0.069, 0.043, GOLD, "brass")
        cap.cyl(0, -0.35, -0.67, 0.31, 1.56, STEEL, "steel", rx=90)
    elif kind == "keys":
        cap.cyl(0, -0.36, z, 0.72, extension + 1.42, paint, finish, rx=90, k="pipe")
        cap.cyl(
            0,
            -0.36,
            extension - 0.48,
            0.591,
            0.05,
            hue if active else "0c1020",
            "glow" if active else "rubber",
            rx=90,
        )
        for depth in (extension - 0.12, -1.29):
            cap.cyl(0, -0.36, depth, 0.743, 0.077, GOLD, "brass", rx=90, k="pipe")
        cap.hoop(0, -0.36, extension, 0.322, STEEL, "steel", k="wire")
    else:
        cap.cyl(0, -0.28, -0.89, 0.12, 1.35, GOLD, "brass", rx=90)
        cap.cyl(0, -0.272, 0, 0.922, 0.34, DARK, "metal")
        cap.cyl(0, -0.21, 0, 0.934, 0.052, GOLD, "brass")
        cap.cyl(0, -0.062, 0, 0.948, 0.124, paint, finish)
        cap.hoop(
            0, -0.003, 0, 0.378, blend(hue, "ffffff", 0.4), "lit" if active else "steel", rx=90, k="wire"
        )
    if pulse > 0.018:
        cap.light(0, 0.27, -0.55, hue, 3.8, 4.6 * pulse)
        cap.light(0, -0.26, -1.35, hue, 3.6, 6 * pulse)
    if 0 <= dt < 0.245:
        for i in range(9):
            p = math.tau * i / 9
            r = 0.026 * (1 - dt / 0.245)
            d = 0.24 + dt * (1.55 + i % 3)
            cap.ball(
                d * math.cos(p),
                dt * (3.3 + i % 3 - 11 * dt),
                d * math.sin(p),
                r,
                0.08 * (1 - dt / 0.245),
                r,
                "ffeac1",
                "glow",
                rz=-45 * math.cos(p),
                detail="pearl",
            )


class Wall:
    def __init__(self, score):
        self.score = score
        self.track = Track(score)
        create_meshes()
        self.rails = [(a, rail_mesh(a, b)) for a, b in self.track.turns]

    def scene(self, t):
        w = World()
        n = w.root
        point = self.track.position(t)
        x, y, z = self.track.follow(t)
        w.camera(
            (x + 2.85 * math.cos(0.85 * t + 0.4), y + 3.45, z + 7.25),
            (x, y + 0.12, z),
            57,
            1.6 * math.sin(1.45 * t),
        )
        w.sun = (-0.56, 0.86, 0.54)
        w.meta.update(time_seconds=t, focus=float(np.linalg.norm(np.array(w.eye) - point)))
        w.shadow = (x, y, 0, 17)
        w.hue = "night"
        n.box(x, y, -2.45, 54, 46, 0.4, "31364b", "rubber", r=0)
        for col in range(math.floor(x / 4) - 3, math.floor(x / 4) + 4):
            n.box(col * 4, y, -2.245, 0.024, 35, 0.012, "171b2c", "metal", r=0)
            for row in range(math.floor(y / 4) - 3, math.floor(y / 4) + 4):
                n.cyl(col * 4, row * 4, -2.225, 0.074, 0.05, STEEL, "metal", rx=90, k="stick")
        for a, prop in self.rails:
            if abs(a.y - y - 2) < 10:
                w.extend(prop)
        for pad in self.track.pads:
            if abs(pad.x - x) < 8 and abs(pad.y - y) < 9:
                instrument(n, pad, self.score.sections[pad.section].instrument, t)
        marble(n, point, t, -point[0] * 147 + point[1] * 9)
        n.light(x - 3, y + 3, 1, "83bcff", 8, 0.56)
        n.light(x + 4, y - 0.5, 0.2, "ff9680", 7, 0.48)
        return w


@lru_cache(maxsize=80)
def font(size):
    return ImageFont.truetype(str(HERE / "fonts/Barlow-ExtraBold.ttf"), size)


def overlay(frame, score, t, mode, years):
    if mode == "clean":
        return frame
    img = Image.fromarray(frame)
    w, h = img.size
    draw = ImageDraw.Draw(img, "RGBA")

    def label(text, y, size, c="ffffff", x=0.5, anchor="mm", limit=0.84):
        px = round(size * w)
        while px > 8 and font(px).getlength(text) > w * limit:
            px -= 1
        draw.text(
            (w * x, h * y),
            text,
            font=font(px),
            fill="#" + c,
            stroke_width=max(1, round(0.004 * w)),
            stroke_fill="#101424",
            anchor=anchor,
        )

    index = max(i for i, s in enumerate(score.sections) if s.start <= t)
    section = score.sections[index]
    total = len(score.sections)
    tint = COLORS[(index * 3) % len(COLORS)]
    if mode == "timeline":
        label(score.title, 0.105, 0.069)
        for j, s in enumerate(score.sections):
            label(
                str(years[j]) + "   " + (s.name if j <= index else "···"),
                0.17 + j * 0.032 if j < 4 else 0.73 + (j - 4) * 0.032,
                0.043,
                "ffffff" if j != index else tint,
                0.095,
                "lm",
                0.81,
            )
    elif mode == "countdown":
        label(score.title, 0.113, 0.067)
        label(f"#{total - index}   {section.name}", 0.177, 0.079, tint)
        for j in range(total):
            x = w * (0.5 + (j - 0.5 * (total - 1)) * min(0.066, 0.78 / total))
            y = 0.223 * h
            r = min(0.018, 0.28 / total) * w
            draw.ellipse(
                (x - r, y - r, x + r, y + r),
                fill="#" + COLORS[3 * j % 8] if j <= index else "#63677c",
                outline="#ffffff",
                width=max(1, round(w * 0.002)),
            )
    else:
        label(score.title, 0.135, 0.093)
        label(section.name, 0.192, 0.041, "ffdc99")
        length = w * 0.36
        y = 0.226 * h
        x = (w - length) / 2
        draw.line((x, y, x + length, y), fill=(255, 255, 255, 75), width=max(1, w // 240))
        draw.line((x, y, x + length * clamp(t / score.duration), y), fill="#ffda91", width=max(1, w // 240))
    return np.asarray(img)
