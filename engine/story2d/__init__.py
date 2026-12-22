"""Small offline cutout stage. Coordinates in a 540 × 960 portrait frame."""

from contextlib import contextmanager
from functools import lru_cache
from math import isfinite
from pathlib import Path

import cv2
import numpy as np
import skia

FONTS = Path(__file__).resolve().parents[1] / "fonts"
CENTER = (270, 480, 1)


def color(value):
    """Hex RGB or AARRGGBB."""
    return int(value if len(value) == 8 else "ff" + value, 16)


@lru_cache(1024)
def paint(value, stroke=0):
    p = skia.Paint(AntiAlias=True)
    if isinstance(value, str):
        p.setColor(color(value))
    else:
        p.setShader(value)
    if stroke:
        p.setStyle(skia.Paint.kStroke_Style)
        p.setStrokeWidth(stroke)
        p.setStrokeCap(skia.Paint.kRound_Cap)
        p.setStrokeJoin(skia.Paint.kRound_Join)
    return p


def gradient(y1, y2, *colors):
    return skia.GradientShader.MakeLinear([(0, y1), (0, y2)], list(map(color, colors)))


@lru_cache
def font(size, face="Barlow-ExtraBold"):
    return skia.Font(skia.Typeface.MakeFromFile(str(FONTS / (face + ".ttf"))), size)


@lru_cache(12)
def plate(path):
    with path.open("rb") as stream:
        image = skia.Image.open(stream)
    if image is None:
        raise ValueError(f"unreadable layer: {path}")
    return image


def dimensions(width):
    if width < 90 or width % 2:
        raise ValueError("width must be even and at least 90")
    return width, round(width * 8 / 9) * 2


class Stage:
    def __init__(self, width):
        self.size = dimensions(width)
        self.pixels = np.empty((*self.size[::-1], 4), np.uint8)
        self.surface = skia.Surface(
            self.pixels,
            skia.ColorType.kRGBA_8888_ColorType,
            skia.AlphaType.kPremul_AlphaType,
        )
        self.c = self.surface.getCanvas()
        self.c.scale(width / 540, self.size[1] / 960)
        self.camera = CENTER
        # Cache the combined print texture and vignette as premultiplied RGBA.
        grain = np.random.default_rng(16).normal(0, 9, self.size[::-1])
        self.pixels.fill(0)
        self.pixels[:, :, :3] = grain.clip(min=0)[:, :, None]
        self.pixels[:, :, 3] = abs(grain)
        self.glow(270, 435, 580, "00030814", "00030814", "b0030814")
        self.overlay = self.pixels.copy()
        self.transmission = np.repeat(255 - self.overlay[:, :, 3:], 4, axis=2)

    @contextmanager
    def at(self, x=0, y=0, scale=1, angle=0, flip=False):
        self.c.save()
        self.c.translate(x, y)
        self.c.rotate(angle)
        self.c.scale(scale, -scale if flip else scale)
        try:
            yield
        finally:
            self.c.restore()

    @contextmanager
    def layer(self, depth=1):
        x, y, z = self.camera
        with self.at(270, 480, 1 + (z - 1) * depth):
            self.c.translate(-270 - (x - 270) * depth, -480 - (y - 480) * depth)
            yield

    def box(self, fill, x, y, w, h, radius=0, stroke=0):
        self.c.drawRoundRect(
            skia.Rect.MakeXYWH(x, y, w, h), radius, radius, paint(fill, stroke)
        )

    def oval(self, fill, x, y, rx, ry=None, stroke=0):
        ry = rx if ry is None else ry
        self.c.drawOval(
            skia.Rect.MakeLTRB(x - rx, y - ry, x + rx, y + ry), paint(fill, stroke)
        )

    def glow(self, x, y, radius, *colors):
        shader = skia.GradientShader.MakeRadial(
            (x, y), radius, list(map(color, colors))
        )
        self.oval(shader, x, y, radius)

    def path(self, fill, *points, stroke=0):
        """Line, quadratic or cubic according to the number of coordinates."""
        p = skia.Path()
        p.moveTo(*points[0])
        draw = {2: p.lineTo, 4: p.quadTo, 6: p.cubicTo}
        for pt in points[1:]:
            draw[len(pt)](*pt)
        if not stroke:
            p.close()
        self.c.drawPath(p, paint(fill, stroke))

    def label(self, text, y, size, fill, x=270, face="Barlow-ExtraBold", stroke=0):
        f = font(size, face)
        self.c.drawString(text, x - f.measureText(text) / 2, y, f, paint(fill, stroke))

    def caption(self, text):
        if not text:
            return
        lines = text.split("\n")
        size = 34
        while (
            size > 12
            and max(font(size).measureText(s.replace("*", "")) for s in lines) > 465
        ):
            size -= 1
        self.box(
            gradient(688, 950, "00050916", "ad050916", "e0050916"), 0, 688, 540, 272
        )
        for i, line in enumerate(lines):
            y = 807 - (len(lines) - 1 - i) * (size + 5)
            parts = line.split("*")
            widths = [font(size).measureText(s) for s in parts]
            x = 270 - sum(widths) / 2
            for j, (s, w) in enumerate(zip(parts, widths)):
                self.label(s, y + 2, size, "080d1a", x + w / 2, stroke=5)
                self.label(s, y, size, "ff665a" if j % 2 else "fff9eb", x + w / 2)
                x += w

    def frame(self, book, time, scenes, root):
        for shot in book["shots"]:
            if time < shot["seconds"]:
                break
            time -= shot["seconds"]
        else:
            raise ValueError("time outside story")
        if time < 0:
            raise ValueError("time outside story")
        u = time / shot["seconds"]
        start = shot.get("from", CENTER)
        end = shot.get("to", start)
        self.camera = tuple(
            a + (b - a) * u * u * (3 - 2 * u) for a, b in zip(start, end)
        )
        self.c.clear(color(shot.get("background", "0c1323")))
        if shot.get("scene"):
            scenes[shot["scene"]](self, shot, time, u)
        for item in shot.get("layers", []):
            with self.layer(item.get("depth", 1)):
                dst = skia.Rect.MakeXYWH(*item.get("rect", (0, 0, 540, 960)))
                self.c.drawImageRect(
                    plate(root / item["image"]),
                    dst,
                    skia.SamplingOptions(skia.FilterMode.kLinear),
                )
        cv2.multiply(self.pixels, self.transmission, dst=self.pixels, scale=1 / 255)
        cv2.add(self.pixels, self.overlay, dst=self.pixels)
        self.caption(
            next((s for t, s in reversed(shot.get("lines", [])) if t <= time), "")
        )
        return self.pixels.copy()


def duration(book, scenes):
    total = 0
    for shot in book["shots"]:
        seconds = shot["seconds"]
        if not isfinite(seconds) or seconds <= 0:
            raise ValueError("invalid shot length")
        if shot.get("scene") not in scenes and (
            shot.get("scene") or not shot.get("layers")
        ):
            raise ValueError(f"unknown scene: {shot.get('scene')}")
        last = -1
        for t, line in shot.get("lines", []):
            if not (0 <= t < seconds and t > last and isinstance(line, str)):
                raise ValueError("invalid caption timing")
            last = t
        for key in ("from", "to"):
            x, y, z = shot.get(key, CENTER)
            if not all(map(isfinite, (x, y, z))) or z <= 0:
                raise ValueError("invalid camera")
        total += seconds
    if not total:
        raise ValueError("empty story")
    return total
