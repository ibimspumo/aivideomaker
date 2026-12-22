"""Social captions, speed badges, and the in-camera replay overlay."""

from town_timing import *
import stickers as st
from projector import project
import textwrap

# Rhythm is in 30fps story frames. The renderer evaluates extra in-betweens at 60 fps.
st.BURSTS = [
    (f, span, 0.5, y, c, d)
    for f, span, y, c, d in [
        (36, 11, 0.48, "ffc24c", 0.145),
        (84, 11, 0.48, "f5ffff", 0.123),
        (119, 12, 0.53, "ffefba", 0.194),
        (142, 9, 0.42, "85e9ff", 0.114),
        (153, 10, 0.415, "ffeb89", 0.143),
        (167, 7, 0.45, "7cefff", 0.241),
        (174, 6, 0.51, "fff5ca", 0.192),
        (180, 7, 0.446, "7cffff", 0.253),
        (198, 10, 0.47, "a3f6ff", 0.139),
        (221, 10, 0.51, "fffcfa", 0.103),
        (231, 12, 0.47, "90edff", 0.154),
        (259, 9, 0.52, "fffcfa", 0.101),
        (283, 8, 0.515, "ffefab", 0.135),
        (294, 13, 0.5, "ffcd61", 0.154),
        (318, 11, 0.57, "d1ffff", 0.151),
        (346, 9, 0.43, "fff4cc", 0.118),
        (366, 9, 0.43, "ffabf9", 0.089),
        (385, 11, 0.378, "ffd244", 0.168),
        (437, 11, 0.46, "f6fcff", 0.12),
        (493, 9, 0.43, "fffffb", 0.165),
        (523, 15, 0.439, "ffc6ff", 0.135),
        (572, 8, 0.45, "ffee8f", 0.184),
        (597, 9, 0.46, "beedff", 0.116),
        (609, 8, 0.45, "d3feff", 0.203),
        (617, 6, 0.44, "fff4d3", 0.234),
        (623, 8, 0.45, "9ff6ff", 0.239),
        (634, 14, 0.46, "a1f2ff", 0.175),
        (657, 13, 0.474, "fffafa", 0.193),
        (681, 13, 0.5, "e0f7ff", 0.144),
        (699, 12, 0.43, "ffefa7", 0.212),
        (717, 9, 0.5, "ffefa7", 0.099),
        (774, 14, 0.45, "ffb094", 0.228),
        (803, 12, 0.42, "fffbda", 0.167),
        (858, 8, 0.55, "a1f5ff", 0.141),
        (912, 10, 0.475, "ffc982", 0.103),
        (935, 10, 0.43, "ffdb42", 0.15),
        (968, 8, 0.41, "cffcff", 0.128),
        (1050, 10, 0.42, "ffe58a", 0.135),
        (1069, 14, 0.36, "ffccf9", 0.206),
        (1106, 9, 0.49, "ffd2ff", 0.135),
        (1185, 11, 0.48, "e2ecff", 0.113),
        (1256, 11, 0.49, "ffedc5", 0.191),
        (1271, 12, 0.46, "ffdc4b", 0.207),
        (1301, 12, 0.44, "ffed95", 0.151),
        (1317, 10, 0.4, "ffffe5", 0.121),
    ]
]


def caption(image, age, text, base=0.72, fill="#ffffff"):
    sprite, dy = st.linesprite(text, 104, fill, 8)
    scale = image.width / 1080
    u = clamp((age + 0.64) / 3.1)
    factor = min(0.83 + 0.17 * pop(u, 0, 1, 2.38), 840 / sprite.width)
    y = (base * 1920 - dy + 0.5 * sprite.height - 6 * sin(pi * u)) * scale
    st.composite(image, sprite, image.width / 2, y, scale * factor)


@lru_cache(None)
def tag(kind, value):
    W = 668
    H = 172
    m = 2
    im = Image.new("RGBA", (W * m, H * m))
    d = ImageDraw.Draw(im)

    def rounded(b, r, c):
        d.rounded_rectangle(tuple(i * m for i in b), radius=r * m, fill="#" + c)

    def line(b, w, c):
        d.line(tuple(i * m for i in b), width=w * m, fill="#" + c)

    def arc(b, a, e, c, w):
        d.arc(tuple(i * m for i in b), a, e, fill="#" + c, width=w * m)

    def word(t, x, y, size, c, font="Barlow-ExtraBold.ttf"):
        ft = ImageFont.truetype(str(R.parents[1] / "engine" / "fonts" / font), m * size)
        bb = ft.getbbox(t)
        d.text((x * m - (bb[0] + bb[2]) / 2, y * m - (bb[1] + bb[3]) / 2), t, font=ft, fill="#" + c)

    col = {"slow": "ff5251", "go": "4ffff3", "gold": "ffcf35", "cam": "ff5554", "pink": "ff85d8"}.get(
        kind, "ffffff"
    )
    rounded((5, 13, 661, 166), 43, "13152b")
    rounded((6, 6, 660, 154), 40, "181c33")
    rounded((13, 13, 653, 146), 35, col)
    rounded((18, 18, 648, 141), 31, "101831")
    if kind in ("slow", "go"):
        for i, c in enumerate(("ef333f", "ffba28", "54f1b1")):
            arc((48, 39, 188, 183), 180 + i * 61, 235 + i * 61, c, 16)
        p = 3.42 if kind == "slow" else 5.94
        line((118, 110, 118 + 58 * cos(p), 110 + 58 * sin(p)), 12, "fcfdfc")
        d.ellipse((106 * m, 98 * m, 130 * m, 122 * m), fill="white")
        word(value, 337, 81, 104, "fff8ed")
        word("MPH", 548, 94, 58, col)
    elif kind == "cam":
        d.ellipse((60 * m, 48 * m, 125 * m, 113 * m), fill="#ff465c")
        word(value, 386, 81, 91, "fff9e2")
    else:
        word(value, 333, 80, 89, "fff9eb")
    return im.resize((W, H), Image.Resampling.LANCZOS)


def overlay(out, f, w):
    W, H = out.size
    for kind, txt, x, y, width, angle in w.meta.get("tags", []):
        a = tag(kind, txt)
        st.composite(out, a, x * W, y * H, W * width / a.width, angle)
    if "accent" in w.meta:
        w.meta["accent"](out, f)
