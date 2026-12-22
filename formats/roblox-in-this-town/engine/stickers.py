from town_timing import *

FONT = str(R.parents[1] / "engine" / "fonts" / "Barlow-ExtraBold.ttf")


@lru_cache(None)
def linesprite(text, size, fill="#faf9f7", bold=7, anchor="ms"):
    m = 3
    fnt = ImageFont.truetype(FONT, size * m)
    stroke = m * bold
    l, t, r, b = fnt.getbbox(text, anchor=anchor)
    ww = math.ceil((r - l) / m) + bold * 4 + 10
    hh = math.ceil((b - t) / m) + bold * 4 + 10
    pic = Image.new("RGBA", (ww * m, hh * m))
    draw = ImageDraw.Draw(pic)
    p = ww * m // 2
    q = -t + (bold * 2 + 2) * m
    for dx, dy, col, fc in [(2, 4, "#0e0b14", "#0e0b14"), (0, 0, "#100d15", fill)]:
        draw.text(
            (p + dx * m, q + dy * m),
            text,
            font=fnt,
            fill=fc,
            stroke_width=stroke,
            stroke_fill=col,
            anchor=anchor,
        )
    return pic.resize((ww, hh), Image.Resampling.LANCZOS), round(q / m)


def composite(im, sprite, x, y, wanted=1, angle=0):
    a = sprite
    if abs(wanted - 1) > 0.0001:
        a = a.resize(
            (max(1, round(a.width * wanted)), max(1, round(a.height * wanted))), Image.Resampling.LANCZOS
        )
    if angle:
        a = a.rotate(angle, Image.Resampling.BICUBIC, expand=True)
    xy = (round(x - a.width * 0.5), round(y - a.height * 0.5))
    im.paste(a, xy, a)


def streaks(image, i):
    active = next((e for e in BURSTS if e[0] <= i < e[0] + e[1]), None)
    if active is None:
        return
    start, span, x, y, col, amount = active
    u = (i - start + 0.45) / span
    shape = min(1.0, u * 4.85) * (1 - sm(u, 0.33, 1.0))
    if shape < 0.016:
        return
    W, H = image.size
    # Draw on a local antialiased plate without moving the rendered scene.
    scale = 2
    a = W * scale
    b = H * scale
    ox, oy = x * a, y * b
    mask = Image.new("L", (a, b))
    d = ImageDraw.Draw(mask)
    rng = np.random.default_rng(start)
    for k in range(47):
        angle = 2 * math.pi * (k + rng.uniform(-0.32, 0.32)) / 47.0
        dx, dy = math.cos(angle), math.sin(angle)
        lim = min((a - ox) / dx if dx > 0 else -ox / dx, (b - oy) / dy if dy > 0 else -oy / dy)
        r = a * amount * shape * rng.uniform(0.31, 1.0) * (0.92 + 0.08 * math.sin(5.2 * u + k))
        perp = a * rng.uniform(0.0018, 0.0092) * shape
        center = lim + perp * 2.7
        px, py = ox + dx * center, oy + dy * center
        apex = (ox + dx * (lim - r), oy + dy * (lim - r))
        d.polygon(
            [(px - dy * perp, py + dx * perp), (px + dy * perp, py - dx * perp), apex],
            fill=round(rng.uniform(97, 195) * shape),
        )
    mask = mask.resize((W, H), Image.Resampling.LANCZOS)
    image.paste("#" + col, (0, 0, W, H), mask)
