"""Elevator set, lens moves and title graphics for Character Drama."""

from functools import lru_cache
from math import sin
from pathlib import Path

from drama_cast import actor, sample
import serious
from PIL import Image, ImageDraw, ImageFont

from engine.scene import World, sm, tiles

FONTS = Path(__file__).resolve().parents[2] / "engine" / "fonts"


@lru_cache(maxsize=32)
def font(size, name="Barlow-ExtraBold"):
    return ImageFont.truetype(str(FONTS / (name + ".ttf")), size)


@lru_cache(maxsize=16)
def indicator(label, number):
    im = Image.new("RGB", (880, 348), "#071223")
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((12, 12, 867, 335), 28, outline="#4a656a", width=4)
    d.text((440, 62), label, font=font(69), anchor="mm", fill="#ffebba")
    d.text((440, 196), number, font=font(208, "Anton-Regular"), anchor="mm", fill="#ff493c")
    for x in (180, 700):
        d.ellipse((x - 29, 131, x + 29, 189), fill="#ffce71")
        d.rounded_rectangle((x - 55, 199, x + 55, 279), radius=27, fill="#ffce71")
    return tiles.set(("drama", label, number), im)


def elevator(w, decor, t):
    n = w.root
    trim, wall = decor["trim"], decor["wall"]
    warm, cold = decor["light"], decor["backlight"]
    (gap,) = sample(decor["doors"], t)
    if decor.get("tone") == "noir":
        industrial(n, decor, gap, t)
        return
    n.light(-1.32, 3.14, 2.26, warm, 8, 1.65)
    n.light(1.63, 2.16, 1.07, "d6edff", 6, 1.35)
    n.light(0.6, 2.75, -2.94, cold, 7, 5)
    n.light(-0.55, 2.31, -0.96, "ff6445", 3, 0.78 + 0.22 * sin(t * 7))
    n.light(0.19, 2.38, -1.69, "ffdab8", 1.77, 0.57)
    n.box(0, -0.07, 0, 7, 0.14, 13, "1a2433", "rubber")
    for i in range(-5, 6):
        n.box(i * 0.42, 0.002, 0.22, 0.011, 0.008, 3.35, trim, "brass")
    n.box(0, 3.72, 0.4, 5, 0.15, 5, wall, "metal")
    for z in (-0.79, 0, 0.79, 1.58):
        n.box(0, 3.62, z, 4.22, 0.065, 0.044, trim, "brass")
        n.box(0, 3.618, z + 0.078, 3.76, 0.062, 0.047, warm, "lit")
    for x in (-1.88, -1.57, -1.26, -0.95, 0.95, 1.26, 1.57, 1.88):
        n.box(x, 3.064, -1.216, 0.026, 0.87, 0.037, trim, "brass")
    n.box(0, 3.06, -1.42, 4.8, 0.97, 0.38, wall, "plastic")
    n.box(0, 2.929, -1.205, 1.28, 0.54, 0.118, trim, "brass", r=0.058)
    n.tile(0, 2.93, -1.141, 1.212, 0.48, indicator(decor["indicator"], decor["number"]), "panel")
    n.box(0, 2.564, -1.21, 4.79, 0.046, 0.089, trim, "brass")
    for s in (-1, 1):
        door = n.at(s * (0.611 + gap * 1.23), 1.275, -1.401)
        door.box(0, 0, 0, 1.219, 2.55, 0.155, "336171", "plastic")
        door.box(-s * 0.583, 0, 0.079, 0.049, 2.54, 0.034, trim, "brass")
        for i in range(4):
            door.box(s * (0.33 + i * 0.063), 0, 0.085, 0.016, 2.53, 0.022, trim, "brass")
        door.box(-s * 0.015, 0.256, 0.079, 0.609, 0.609, 0.026, trim, "brass", rz=45)
        door.box(-s * 0.015, 0.256, 0.096, 0.558, 0.558, 0.021, wall, "plastic", rz=45)
        door.box(-s * 0.015, 0.256, 0.117, 0.148, 0.148, 0.018, warm, "lit", rz=45)
        n.box(s * 1.727, 1.31, -1.21, 1.024, 2.62, 0.26, wall, "plastic")
        n.box(s * 1.235, 1.315, -1.066, 0.087, 2.63, 0.081, trim, "brass")
        n.box(s * 1.373, 1.33, -1.06, 0.051, 2.388, 0.043, warm, "glow")
        n.box(s * 2.15, 1.84, 0.5, 0.15, 3.68, 4.2, wall, "plastic")
        for j in range(9):
            n.box(s * 2.052, 1.77, -1 + j * 0.41, 0.055, 3.53, 0.041, trim, "brass")
        n.cyl(s * 1.985, 1.019, 0.48, 0.082, 3.3, trim, "brass", rx=90)
        for j in range(4):
            z = -3.2 - j * 1.02
            n.box(s * 1.4, 1.6, z, 0.14, 3.2, 0.98, "092340", "metal")
            n.box(s * 1.25, 1.68, z, 0.068, 2.91, 0.068, cold, "glow")
    for j in range(4):
        n.box(0, 3.1, -3.2 - j * 1.02, 2.51, 0.059, 0.067, cold, "lit")
    n.box(0, 1.82, -7.2, 5, 4, 0.1, "092240")
    n.hoop(0, 1.89, -7.03, 1.15, cold, "glow", k="wire")


def point(n, spec, progress):
    """Foreground insert. Finger and cuff share a wrist pivot."""
    reach = sm(progress, 0.04, 0.52) * (1 - sm(progress, 0.77, 1.06))
    wrist = n.at(-0.188, 1.94 + 0.405 * reach, -0.29 - 0.055 * reach, rx=-21, rz=-12 + 5 * reach)
    skin = spec["skin"]
    wrist.cyl(0, -0.282, 0, 0.177, 0.48, spec["coat"], "fabric")
    wrist.cyl(0, -0.056, 0, 0.171, 0.071, spec["accent"], "cloth")
    wrist.ball(0, 0.044, 0, 0.172, 0.194, 0.121, skin, "skin")
    wrist.ball(0.071, 0.077, -0.033, 0.069, 0.154, 0.082, skin, "skin", rz=-32)
    for i in range(3):
        wrist.ball(-0.065 + i * 0.039, 0.109, -0.017, 0.053, 0.092, 0.115, skin, "skin")
    wrist.ball(0.046, 0.188, 0, 0.048, 0.221, 0.053, skin, "skin")


def stage(data, t):
    start = 0
    for shot in data["shots"]:
        if t < shot["until"]:
            break
        start = shot["until"]
    else:
        raise ValueError("Zeitpunkt außerhalb des Schnitts")
    p = (t - start) / (shot["until"] - start)
    w = World()
    w.meta["time_seconds"] = t
    w.hue, w.sun, w.shadow = "night", (-0.41, 0.63, 0.94), (0, 1.6, -0.6, 8)
    w.dolly(p, shot["from"], shot.get("to", shot["from"]))
    elevator(w, data["set"], t)
    for i, (name, spec) in enumerate(data["cast"].items()):
        if "copy" in spec:
            spec = data["cast"][spec["copy"]] | spec
        speaking = sm(p, 0.02, 0.11) * (1 - sm(p, 0.76, 0.9)) if name == shot.get("speaker") else 0
        if spec["style"] in ("crew", "bob"):
            serious.actor(w.root, spec, t, speaking, i)
        else:
            actor(w.root, spec, t, speaking, i * 0.68)
    if "point" in shot:
        insert = data["cast"][shot["point"]]
        point(w.root, data["cast"].get(insert.get("copy"), {}) | insert, p)
    line = shot.get("caption", "")
    for when, text in shot.get("lines", []):
        if t < start + when:
            break
        line = text
    return w, line


def caption(im, text, noir=False):
    if not text:
        return im
    draw = ImageDraw.Draw(im)
    words = text.split()
    size = int(im.width * (0.058 if noir else 0.091))
    while size > 1:
        f = font(size)
        widths = [f.getlength(word.lstrip("*") + " ") for word in words]
        if sum(widths) < 0.91 * im.width:
            break
        size -= 1
    x = (im.width - sum(widths) + f.getlength(" ")) / 2
    for word, width in zip(words, widths):
        color = ("#ffae8c" if noir else "#ffd44a") if word.startswith("*") else "#fffaf1"
        draw.text(
            (x, im.height * (0.792 if noir else 0.737)),
            word.lstrip("*"),
            font=f,
            anchor="lm",
            fill=color,
            stroke_width=max(1, round(size * (0.058 if noir else 0.085))),
            stroke_fill="#0e0b1c",
        )
        x += width
    return im


def industrial(n, decor, gap, t):
    wall, trim, warm, cold = [decor[k] for k in ("wall", "trim", "light", "backlight")]
    n.light(-0.89, 2.94, 1.22, warm, 5, 1.49)
    n.light(1.02, 2.55, 0.47, cold, 3.8, 0.47)
    n.light(0.74, 2.73, -3.35, cold, 5.5, 2.6)
    n.light(-0.58, 2.62, -1.59, "feb88a", 2.0, 0.46)
    n.light(0.29, 2.88, -1.02, "fc4434", 1.94, 0.68 + 0.13 * sin(t * 4.4))
    n.box(0, -0.08, -1, 5, 0.16, 15, "343a3b", "rubber")
    n.box(0, 3.36, 0.2, 4.4, 0.15, 4.8, wall, "cloth")
    n.box(0, 3.02, -1.43, 4, 0.93, 0.38, wall, "metal")
    n.box(0, 2.929, -1.205, 1.285, 0.554, 0.123, "161c1d", "metal", r=0.025)
    n.tile(0, 2.93, -1.141, 1.212, 0.48, indicator(decor["indicator"], decor["number"]), "panel")
    for s in (-1, 1):
        for j in range(4):
            n.box(s * 1.53, 1.685, -1 + j * 0.95, 0.11, 3.32, 0.935, wall, "metal")
        n.box(s * 1.44, 1.27, -1.37, 0.81, 2.54, 0.15, wall, "metal")
        n.box(s * 1.16, 1.26, -1.25, 0.18, 2.56, 0.16, "212523", "rubber")
        n.box(s * 1.35, 1.29, -1.17, 0.071, 2.49, 0.044, trim, "metal")
        n.cyl(s * 1.386, 1.12, 0.42, 0.074, 3.5, trim, "steel", rx=90)
        n.box(s * 0.66, 3.26, 0.06, 0.24, 0.055, 2.5, warm, "lit")
        door = n.at(s * (0.55 + gap * 1.11), 1.275, -1.401)
        door.box(0, 0, 0, 1.092, 2.55, 0.155, "626865", "metal")
        door.box(-s * 0.528, 0, 0.077, 0.028, 2.54, 0.034, "2a3334", "rubber")
        door.box(0, 0.82, 0.078, 1.09, 0.018, 0.02, "303b3c", "metal")
        for j in range(6):
            n.box(s * 1.32, 1.6, -2.15 - j * 1.04, 0.105, 3.25, 1.02, "435453", "rubber")
            n.box(s * 1.24, 1.6, -2.12 - j * 1.04, 0.092, 3.25, 0.084, "253032", "metal")
    for j in range(5):
        n.box(0, 2.861, -2.57 - j * 1.08, 2.65, 0.096, 1.063, "344040", "metal")
        n.box(0, 2.807, -2.57 - j * 1.08, 1.38, 0.05, 0.087, cold, "lit")
    n.box(0, 1.5, -7.2, 3, 3, 0.12, "151a1f", "rubber")
