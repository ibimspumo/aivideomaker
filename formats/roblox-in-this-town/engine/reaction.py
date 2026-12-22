"""Fast edition: performance inserts, lens moves and short, motivated comic accents."""

from town_timing import *
from room import room, plays
from PIL import Image, ImageDraw


def frame(f):
    w = World()
    n = room(w, f, "face")
    w.scene = "Tuesday reaction"
    q = pop(f, 574, 577.24, 0.51)
    plays(
        n,
        "hero",
        f,
        head=(0.5 + 3 * q, 16 - 18 * q, 4 - 4.9 * q),
        body=(1, 3.8, 1.9),
        mood="deadpan",
        typing=0.0,
        blink=False,
        arms=[(-83, 12, -2), (-81, 23.5, 23.7)],
    )
    w.camera(
        (1.1 - 0.532 * q, 4.903 - 0.334 * q, 5.194 - 0.857 * q),
        (0.018, 4.299, 0.17),
        44.03 - 6 * q,
        0.67 - 2.77 * q,
    )
    return w
