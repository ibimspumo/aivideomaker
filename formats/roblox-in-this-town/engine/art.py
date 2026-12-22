"""Original vector artwork for the avatars' UV expressions and in-world props."""

from stage import *
import skia
from PIL import Image, ImageFont, ImageDraw

SIZE = 768
FONTS = R.parents[1] / "engine" / "fonts"
INK = "15101c"


class Draw:
    def __init__(self):
        self.s = skia.Surface(SIZE, SIZE)
        self.c = self.s.getCanvas()
        self.c.clear(0)
        self.c.scale(SIZE / 1000, SIZE / 1000)

    def paint(self, c, sw=0):
        if isinstance(c, str):
            c = skia.Color(*bytes.fromhex(c.replace("#", "")))
        p = skia.Paint(Color=c, AntiAlias=True)
        if sw:
            p.setStyle(skia.Paint.kStroke_Style)
            p.setStrokeWidth(sw)
            p.setStrokeCap(skia.Paint.kRound_Cap)
            p.setStrokeJoin(skia.Paint.kRound_Join)
        return p

    def oval(self, x, y, w, h, c=INK, sw=0):
        self.c.drawOval(skia.Rect.MakeXYWH(x - w / 2, y - h / 2, w, h), self.paint(c, sw))

    def path(self, pts, c=INK, sw=0):
        p = skia.Path()
        p.moveTo(*pts[0])
        for pt in pts[1:]:
            if len(pt) == 2:
                p.lineTo(*pt)
            elif len(pt) == 4:
                p.quadTo(*pt)
            elif len(pt) == 6:
                p.cubicTo(*pt)
        if not sw:
            p.close()
        self.c.drawPath(p, self.paint(c, sw))

    def rect(self, x, y, w, h, c=INK, r=0, sw=0):
        self.c.drawRoundRect(skia.Rect.MakeXYWH(x, y, w, h), r, r, self.paint(c, sw))

    def line(self, x, y, u, v, c=INK, sw=21):
        self.path([(x, y), (u, v)], c, sw)

    def finish(self, key):
        im = self.s.makeImageSnapshot().toarray(
            colorType=skia.ColorType.kRGBA_8888_ColorType, alphaType=skia.AlphaType.kUnpremul_AlphaType
        )
        return tiles.set(key, Image.fromarray(im))


@lru_cache(None)
def face(mood="smile", grandma=False, speech=0, shut=False):
    key = str(("face", mood, grandma, speech, shut))
    d = Draw()
    eyes = {
        "laugh": "happy",
        "grin": "happy",
        "pleased": "happy",
        "shout": "mad",
        "angry": "mad",
        "baffled": "shock",
        "gasp": "shock",
        "proud": "smug",
        "wink": "wink",
        "side": "side",
        "grump": "side",
        "deadpan": "flat",
        "tired": "flat",
        "evil": "mad",
        "snore": "happy",
        "think": "think",
        "sad": "sad",
        "frown": "sad",
        "huh": "think",
        "sweat": "shock",
        "stare": "stare",
        "ooh": "shock",
    }.get(mood, "normal")
    for i in [-1, 1]:
        x = 500 + i * 166
        y = 449

        def pt(xx, yy):
            return x + i * xx, yy

        if grandma and eyes != "shock":
            d.oval(x + 65 * i, 565, 99, 42, skia.Color(249, 113, 99, 133))
            d.path([pt(70, 520), pt(80, 514)], "d38965", 11)
            d.path([pt(64, 539), pt(80, 536)], "d38965", 10)
        if eyes == "sad" or mood in ("baffled", "sweat"):
            d.path([pt(-60, 297), (*pt(-24, 347), *pt(63, 351))], INK, 25)
        if eyes == "think" and i == -1 or eyes == "side" and i == 1 or eyes == "smug" and i == 1:
            d.path([pt(-64, 326), (*pt(4, 269), *pt(68, 310))], INK, 25)
        elif eyes == "think" and i == 1 or eyes == "smug" and i == -1:
            d.path([pt(-60, 365), (*pt(11, 354), *pt(68, 323))], INK, 26)
        if eyes == "shock":
            d.path([pt(-74, 295), (*pt(5, 235), *pt(74, 303))], INK, 24)
        if eyes == "flat":
            d.line(*pt(-63, 345), *pt(64, 341), INK, 19)
        if shut:
            d.path([pt(-43, y + 23), (*pt(0, y + 29), *pt(43, y + 19))], INK, 24)
            continue
        if eyes == "happy" or eyes == "wink" and i == 1:
            d.path([pt(-47, y + 30), (*pt(-2, y - 58), *pt(55, y + 22))], INK, 27)
        elif eyes == "mad":
            d.path([pt(-93, 420), pt(-96, 380), pt(111, 310), pt(93, 368)], INK)
            d.oval(x, y + 15, 61, 103)
        elif eyes == "shock":
            d.oval(x, y, 131, 161, "fffcfa")
            d.oval(x, y, 134, 164, INK, 17)
            d.oval(x - 3, y + 1, 36 if mood != "gasp" else 56, 48 if mood != "gasp" else 74)
        elif eyes == "flat":
            d.path([pt(-43, 448), (*pt(-38, 528), *pt(33, 528), *pt(42, 448))])
            d.line(*pt(-68, 443), *pt(63, 443), INK, 24)
        else:
            x += 26 if eyes == "side" else 0
            ww = 64 if not grandma else 57
            hh = 129 if eyes != "stare" else 171
            if eyes == "smug":
                hh = 109
            d.oval(x, y, ww, hh)
            if eyes != "stare":
                d.oval(x - 8, y - hh * 0.235, 16, 19, "fffef9")
            if grandma:
                d.path([pt(10, 408), (*pt(38, 409), *pt(60, 377))], INK, 16)
                d.line(*pt(23, 422), *pt(62, 411), INK, 14)
        if mood in ("grin", "pleased", "laugh") and not grandma:
            d.oval(x + 67 * i, 560, 92, 41, skia.Color(255, 131, 99, 133))
    if mood == "sweat":
        d.path(
            [
                (804, 303),
                (827, 363, 862, 413),
                (885, 466, 809, 494, 777, 460),
                (746, 430, 791, 348, 804, 303),
            ],
            "2ac8f7",
        )
        d.oval(801, 403, 15, 37, "dcfcff")
    if speech == 1:
        d.oval(500, 645, 89, 113)
    elif speech == 2 or mood == "laugh":
        d.path([(365, 597), (495, 640, 635, 597), (625, 812, 380, 812, 365, 597)])
        d.path([(398, 615), (519, 645, 601, 614), (599, 646), (510, 670, 402, 646)], "fffaf1")
        d.path([(440, 716), (500, 675, 562, 714), (507, 771, 440, 716)], "ef6e75")
    elif speech == 3:
        d.path([(404, 612), (496, 645, 601, 603), (590, 711, 402, 710, 404, 612)])
        d.path([(436, 662), (502, 629, 565, 661), (511, 704, 436, 662)], "ef6978")
    elif mood in ("baffled", "huh", "ooh", "gasp", "snore", "sweat"):
        d.oval(500, 653, 85 if mood == "huh" else 118, 103 if mood in ("baffled", "huh") else 165)
        if mood == "gasp":
            d.oval(503, 698, 65, 41, "e5586b")
    elif mood in ("angry", "frown", "sad"):
        d.path([(392, 688), (488, 571, 614, 688)], INK, 29)
    elif mood in ("deadpan", "stare", "grump", "tired"):
        d.line(425, 638, 579, 638, INK, 26)
    elif mood in ("think", "side"):
        d.path([(435, 650), (494, 616, 574, 652)], INK, 25)
    elif mood in ("smug", "proud", "wink", "evil"):
        d.path([(370, 625), (467, 748, 651, 559)], INK, 29)
    elif mood in ("grin", "shout"):
        d.path([(337, 589), (500, 654, 660, 589), (600, 777, 386, 782, 337, 589)], "fffefa")
        d.path([(337, 589), (500, 654, 660, 589), (600, 777, 386, 782, 337, 589)], INK, 26)
    else:
        d.path([(361, 594), (460, 738, 563, 736, 642, 592)], INK, 30)
    return d.finish(key)


@lru_cache(None)
def label(words, fg="ffffff", bg="", ar=3.0, font="Barlow-ExtraBold.ttf", padding=0.07):
    """Rectangular sign, returned as a square texture with its aspect restored in 3D."""
    k = str(("label", words, fg, bg, ar, font, padding))
    height = 512
    width = int(ar * height)
    im = Image.new("RGBA", (width, height), "#" + bg if bg else (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    fp = FONTS / font
    fs = ImageFont.truetype(str(fp), 360)
    lo, top, hi, bt = fs.getbbox(words)
    fs = ImageFont.truetype(
        str(fp), int(360 * (1 - 2 * padding) * min(width / max(hi - lo, 1), height / max(bt - top, 1)))
    )
    lo, top, hi, bt = fs.getbbox(words)
    d.text(((width - lo - hi) * 0.5, (height - top - bt) * 0.5), words, font=fs, fill="#" + fg)
    return tiles.set(k, im)


@lru_cache(None)
def icon(kind, fg="ffffff", bg=""):
    d = Draw()
    if bg:
        d.rect(0, 0, 1000, 1000, bg)
    if kind == "bolt":
        d.path([(469, 80), (833, 80), (573, 408), (837, 408), (264, 946), (416, 558), (173, 558)], fg)
    elif kind == "star":
        d.path(
            [
                (
                    500 + (486 if i % 2 == 0 else 240) * sin(i * pi * 0.2),
                    515 - (486 if i % 2 == 0 else 240) * cos(i * pi * 0.2),
                )
                for i in range(10)
            ],
            fg,
        )
    elif kind == "electric":
        d.path([(10, 540), (307, 540), (443, 202), (584, 814), (708, 540), (990, 540)], fg, 75)
    elif kind == "alert":
        d.rect(430, 135, 140, 487, fg, 65)
        d.oval(500, 780, 172, 172, fg)
    elif kind == "cross":
        d.oval(500, 500, 852, 852, fg, 122)
        d.line(215, 211, 796, 786, fg, 130)
    elif kind == "flower":
        for i in range(6):
            d.oval(500 + 282 * cos(i * pi / 3), 500 + 282 * sin(i * pi / 3), 378, 378, fg)
        d.oval(500, 500, 342, 342, "ffbc30")
    elif kind == "paw":
        d.oval(500, 675, 491, 410, fg)
        for a, b in [(135, 434), (367, 248), (628, 248), (858, 434)]:
            d.oval(a, b, 203, 281, fg)
    elif kind == "pad":
        d.path(
            [
                (106, 384),
                (137, 211, 325, 246, 393, 293),
                (579, 293),
                (650, 253, 846, 168, 898, 392),
                (982, 719),
                (995, 909, 832, 861, 732, 685),
                (263, 685),
                (171, 860, 11, 931, 24, 714),
            ],
            fg,
        )
        d.line(202, 475, 399, 475, "13254b", 75)
        d.line(301, 372, 301, 578, "13254b", 75)
        d.oval(678, 498, 85, 85, "ff595b")
        d.oval(777, 399, 85, 85, "ffcb36")
    return d.finish(str((kind, fg, bg)))


@lru_cache(None)
def brand():
    # A negative index selects the standalone high-resolution brand sampler.
    return -1
