"""Procedural 3D stage. Y is up, +Z is the actor's neutral forward direction.
Angles are degrees. All sizes are in studs, all rigs can be posed out of order.
"""

import numpy as np, math
from math import sin, cos, pi, radians, sqrt
from collections import defaultdict
from functools import lru_cache
from pathlib import Path

D = Path(__file__).resolve().parent
R = D.parent
F = np.float32
I = np.eye(4, dtype=F)


def v(*a):
    return np.array(a, dtype=F)


def unit(a):
    return a / max(1e-10, np.linalg.norm(a))


def clamp(x, a=0, b=1):
    return max(a, min(b, x))


def mix(a, b, u):
    return a + (b - a) * u


def lerp(a, b, u):
    return tuple(mix(x, y, u) for x, y in zip(a, b))


def sm(t, a=0, b=1):
    t = clamp((t - a) / (b - a))
    return t * t * (3 - 2 * t)


def eased(t, a, b):
    return 0.5 * clamp((t - a) / (b - a)) + 0.5 * sm(t, a, b)


def pop(t, a, b, s=1.5):
    t = clamp((t - a) / (b - a)) - 1
    return 1 + (s + 1) * t**3 + s * t * t


def pulse(t, a, b, c):
    return sm(t, a, b) * (1 - sm(t, b, c))


def sine(t, f=1, p=0):
    return sin(2 * pi * t * f + p)


def trs(x=0, y=0, z=0, rx=0, ry=0, rz=0, s=1):
    a, b, c = radians(rx), radians(ry), radians(rz)
    X, Y, Z = cos(a), cos(b), cos(c)
    A, B, C = sin(a), sin(b), sin(c)
    i, j, k = (s, s, s) if isinstance(s, (int, float, np.number)) else s
    return np.array(
        [
            [(Y * Z + B * A * C) * i, (-Y * C + B * A * Z) * j, B * X * k, x],
            [X * C * i, X * Z * j, -A * k, y],
            [(-B * Z + Y * A * C) * i, (B * C + Y * A * Z) * j, Y * X * k, z],
            [0, 0, 0, 1],
        ],
        dtype=F,
    )


@lru_cache(None)
def rgb(c):
    if isinstance(c, tuple):
        return c
    return tuple(x / 255 for x in bytes.fromhex(c.lstrip("#")))


def tint(c, m):
    return tuple(x * m for x in rgb(c))


def blend(c1, c2, s):
    return tuple(lerp(rgb(c1), rgb(c2), s))


def corners(row, idx):
    a, b, c, d = idx
    return [row[k] for k in (a, b, c, a, c, d)]


# Each vertex is position, normal, UV. Box vertices are a signed corner and a
# normal, expanded by an absolute radius in the shader for consistent bevels.
G = {}


def grid(name, rows, flat=False):
    a = np.asarray(rows, dtype=F)
    full = np.arange(a.shape[0] * a.shape[1]).reshape(a.shape[:2])
    q = full[:-1, :-1].ravel()
    w = a.shape[1]
    b = a.reshape(-1, 8)[np.stack([q, q + 1, q + 1 + w, q, q + 1 + w, q + w], axis=1).ravel()]
    if flat:
        t = b[:, :3].reshape(-1, 3, 3)
        n = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0])
        n /= np.maximum(1e-8, np.linalg.norm(n, axis=1, keepdims=True))
        if (n * b[1::3, 3:6]).sum() < 0:
            n = -n
        b[:, 3:6] = n.repeat(3, axis=0)
    G[name] = np.ascontiguousarray(b)
    return name


def make_box(name, num):
    arr = []
    for axis in (0, 1, 2):
        for sign in (-1, 1):
            rows = []
            coords = [-1, 1] if num == 0 else ([-3, -1, 1, 3] if num == 1 else [-3, -2, -1, 1, 2, 3])
            for h in coords:
                row = []
                for w in coords:
                    p = np.zeros(3)
                    n = p.copy()
                    n[axis] = sign
                    p[axis] = sign * 0.5
                    for a, b in [(1, w), (2, h)]:
                        j = (axis + a) % 3
                        p[j] = math.copysign(0.5, b)
                        if num and abs(b) > 1:
                            n[j] = math.copysign((abs(b) - 1) * 0.5, b)
                    n = unit(n)
                    row.append([*p, *n, float(w > 0), float(h > 0)])
                rows.append(row)
            grid("tmp", rows)
            arr.append(G.pop("tmp"))
    G[name] = np.vstack(arr)


def lathe(name, curve, steps=28, face=False, flat=False):
    rows = []
    for q, (y, r) in enumerate(curve):
        y0, r0 = curve[max(0, q - 1)]
        y1, r1 = curve[min(len(curve) - 1, q + 1)]
        u = unit(v(y1 - y0, r0 - r1))
        row = []
        for j in range(steps + 1):
            a = (j / steps - 0.5) * 2 * pi
            uv = (0.5 + a / 2.0, 0.5 + y / 1.26) if face else (j / steps, y + 0.5)
            row.append([sin(a) * r, y, cos(a) * r, sin(a) * u[0], u[1], cos(a) * u[0], *uv])
        rows.append(row)
    return grid(name, rows, flat)


def ellipsoid(name, n=24, m=14, flat=False):
    rows = []
    for i in range(m + 1):
        a = (i / m - 0.5) * pi
        row = []
        for j in range(n + 1):
            b = 2 * pi * j / n
            vec = (cos(a) * sin(b), sin(a), cos(a) * cos(b))
            row.append([*(p * 0.5 for p in vec), *vec, j / n, i / m])
        rows.append(row)
    return grid(name, rows, flat)


def ring(name, r=0.1, n=36, m=10):
    rows = []
    for i in range(n + 1):
        angle = i * 2 * pi / n
        row = []
        for j in range(m + 1):
            a = j * 2 * pi / m
            d = 1 + r * cos(a)
            row.append(
                [
                    d * sin(angle),
                    d * cos(angle),
                    r * sin(a),
                    cos(a) * sin(angle),
                    cos(a) * cos(angle),
                    sin(a),
                    i / n,
                    j / m,
                ]
            )
        rows.append(row)
    return grid(name, rows)


def tube(name, points, radii, sides=8, front=(0, 0, 1), flat=False, ratio=1.0):
    """A swept, optionally tapered elliptical profile. Used for sculpted hair and cables."""
    rows = []
    P = np.array(points, dtype=F)
    for k, o in enumerate(P):
        t = unit(P[min(len(P) - 1, k + 1)] - P[max(0, k - 1)])
        a = unit(np.cross(t, v(*front)))
        if np.linalg.norm(a) < 0.1:
            a = unit(np.cross(t, v(0, 1, 0)))
        b = unit(np.cross(a, t))
        row = []
        for j in range(sides + 1):
            an = 2 * pi * j / sides
            norm = unit(a * cos(an) + b * sin(an) / ratio)
            pos = o + radii[k] * (a * cos(an) + b * sin(an) * ratio)
            row.append([*pos, *norm, j / sides, k / (len(P) - 1)])
        rows.append(row)
    return grid(name, rows, flat)


def path4(p0, p1, p2, p3, n):
    return [
        tuple(
            (1 - t) ** 3 * v(*p0)
            + 3 * t * (1 - t) ** 2 * v(*p1)
            + 3 * t * t * (1 - t) * v(*p2)
            + t**3 * v(*p3)
        )
        for t in np.linspace(0, 1, n)
    ]


def init():
    make_box("box", 0)
    make_box("soft", 1)
    make_box("bevel", 2)
    ellipsoid("sphere")
    ellipsoid("pearl", 12, 8)
    ellipsoid("rock", 10, 7, True)
    ellipsoid("clump", 7, 5, True)
    curve = [
        (-0.5, 0),
        (-0.5, 0.465),
        (-0.499, 0.485),
        (-0.49, 0.497),
        (-0.475, 0.5),
        (0.475, 0.5),
        (0.49, 0.497),
        (0.499, 0.485),
        (0.5, 0.465),
        (0.5, 0),
    ]
    lathe("cylinder", curve, 32)
    lathe("stick", [(-0.5, 0), (-0.5, 0.49), (-0.495, 0.5), (0.495, 0.5), (0.5, 0.49), (0.5, 0)], 12)
    lathe("cone", [(-0.5, 0), (-0.5, 0.499), (-0.496, 0.5), (0.5, 0.001)], 16, False, True)
    lathe("pot", [(-0.5, 0), (-0.5, 0.37), (-0.49, 0.37), (0.47, 0.5), (0.5, 0.495), (0.5, 0)], 22)
    lathe(
        "head",
        [
            (-0.623, 0),
            (-0.623, 0.445),
            (-0.617, 0.501),
            (-0.601, 0.544),
            (-0.566, 0.59),
            (-0.515, 0.619),
            (-0.46, 0.632),
            (-0.4, 0.634),
            (0.405, 0.634),
            (0.466, 0.63),
            (0.525, 0.608),
            (0.574, 0.574),
            (0.61, 0.523),
            (0.623, 0.465),
            (0.623, 0),
        ],
        64,
        True,
    )
    ring("hoop", 0.10)
    ring("wire", 0.055)
    ring("fat", 0.22)
    grid("tile", [[[x, y, 0, 0, 0, 1, x + 0.5, y + 0.5] for x in [-0.5, 0.5]] for y in [-0.5, 0.5]])
    # A triangular prism with cap at Y+.5.
    p = np.array(
        [
            [-0.5, -0.5, -0.5],
            [0.5, -0.5, -0.5],
            [0, 0.5, -0.5],
            [-0.5, -0.5, 0.5],
            [0.5, -0.5, 0.5],
            [0, 0.5, 0.5],
        ]
    )
    out = []
    for a, b, c in [(0, 2, 1), (3, 4, 5), (0, 1, 4), (0, 4, 3), (1, 2, 5), (1, 5, 4), (2, 0, 3), (2, 3, 5)]:
        n = unit(np.cross(p[b] - p[a], p[c] - p[a]))
        for k in (a, b, c):
            out.append([*p[k], *n, p[k, 0] + 0.5, p[k, 1] + 0.5])
    G["tri"] = np.array(out, F)


init()
# Metallic, neon etc. are separate channels to keep draw calls instanced.
MAT = {
    "plain": 0,
    "plastic": 1,
    "oak": 2,
    "cloth": 3,
    "stone": 4,
    "metal": 5,
    "lit": 6,
    "glass": 7,
    "road": 8,
    "brick": 9,
    "floor": 10,
    "skin": 11,
    "face": 12,
    "wood": 13,
    "wall": 14,
    "leaf": 15,
    "print": 16,
    "screen": 17,
    "hair": 18,
    "glow": 19,
    "hairline": 20,
    "panel": 21,
    "eye": 22,
}

# The semantic channel remains available to the original shader. Extra
# material names select a row in the native PBR table via instance slot 18.
from engine.materials import Library

materials = Library(MAT)


def load_materials(path):
    materials.load(path)
    MAT.update(materials.channels)


load_materials(Path(__file__).resolve().parents[3] / "engine" / "materials.json")


class Node:
    __slots__ = ("world", "m")

    def __init__(self, world, m=I):
        self.world = world
        self.m = m

    def at(self, x=0, y=0, z=0, rx=0, ry=0, rz=0, s=1):
        return Node(self.world, self.m @ trs(x, y, z, rx, ry, rz, s))

    def pos(self, x=0, y=0, z=0):
        return self.m[:3, :3] @ v(x, y, z) + self.m[:3, 3]

    def draw(self, k, x, y, z, w, h, d, c, mat="plain", rx=0, ry=0, rz=0, r=0, tex=0):
        if min(w, h, d) < 0.00001:
            return
        m = self.m @ trs(x, y, z, rx, ry, rz, (w, h, d))
        self.world.put(k, m, c, mat, r, tex)

    def mesh(self, k, c, mat="plain", tex=0):
        self.world.put(k, self.m, c, mat, 0, tex)

    def box(self, x, y, z, w, h, d, c, mat="plain", rx=0, ry=0, rz=0, r=0.015, tex=0):
        r = min(r, min(w, h, d) * 0.49)
        self.draw(
            "box" if r <= 0.001 else ("soft" if r < 0.06 else "bevel"),
            x,
            y,
            z,
            w,
            h,
            d,
            c,
            mat,
            rx,
            ry,
            rz,
            r,
            tex,
        )

    def ball(self, x, y, z, w, h, d, c, mat="plastic", rx=0, ry=0, rz=0, detail="sphere"):
        self.draw(detail, x, y, z, w, h, d, c, mat, rx, ry, rz)

    def cyl(self, x, y, z, w, h, c, mat="plastic", rx=0, ry=0, rz=0, k="cylinder", d=None):
        self.draw(k, x, y, z, w, h, d or w, c, mat, rx, ry, rz)

    def hoop(self, x, y, z, r, c, mat="plastic", rx=0, ry=0, rz=0, k="hoop"):
        self.draw(k, x, y, z, r, r, r, c, mat, rx, ry, rz)

    def line(self, a, b, d, c, mat="plain", k="stick", depth=None):
        a = v(*a)
        b = v(*b)
        j = b - a
        axis = unit(j)
        if np.linalg.norm(j) < 0.0001:
            return
        i = unit(np.cross(axis, v(0, 0, 1) if abs(axis[2]) < 0.98 else v(0, 1, 0)))
        m = I.copy()
        m[:3, 0] = i * d
        m[:3, 1] = j
        m[:3, 2] = np.cross(i, axis) * (depth or d)
        m[:3, 3] = (a + b) * 0.5
        self.world.put(k, self.m @ m, c, mat, 0, 0)

    def tile(self, x, y, z, w, h, tex, mat="print", rx=0, ry=0, rz=0, c="ffffff"):
        self.draw("tile", x, y, z, w, h, 1, c, mat, rx, ry, rz, 0, tex)

    def light(self, x, y, z, c, r, power=1):
        self.world.lights.append(((*self.pos(x, y, z), r), (*rgb(c), power)))

    def mark(self, name, p=(0, 0, 0), h=1.25, role="head"):
        self.world.markers.append([name, self.pos(*p), h, role])

    def paste(self, prop):
        for (x, y, z, radius), color in prop.lights:
            self.world.lights.append(((*self.pos(x, y, z), radius), color))
        for k, a in prop.parts.items():
            t = a.copy()
            t[:, :12].reshape(-1, 3, 4)[:] = self.m[:3, :3] @ a[:, :12].reshape(-1, 3, 4)
            t[:, [3, 7, 11]] += self.m[:3, 3]
            self.world.groups[k].append(t)


class World:
    def __init__(self):
        self.raw = defaultdict(list)
        self.groups = defaultdict(list)
        self.root = Node(self)
        self.markers = []
        self.lights = []
        self.eye = (0, 5, 12)
        self.aim = (0, 3, 0)
        self.fov = 52
        self.roll = 0
        self.hue = "sun"
        self.sun = (-0.6, 0.9, 0.45)
        self.shadow = (0, 2, 0, 35)
        self.scene = ""
        self.meta = {}
        self.parts = {}

    def put(self, k, m, c, mat, r, tex):
        if isinstance(tex, str):
            tex = tiles.id(tex)
        self.raw[k].append(
            (*m[:3, :].ravel(), *rgb(c), MAT[mat], r, float(tex), materials.indices.get(mat, 0), 0.0)
        )

    def finish(self):
        for k, raw in self.raw.items():
            self.groups[k].append(np.asarray(raw, F).reshape(-1, 20))
        self.parts = {k: (g[0] if len(g) == 1 else np.concatenate(g)) for k, g in self.groups.items() if g}
        self.raw.clear()
        self.groups.clear()
        return self

    def extend(self, world):
        for k, a in world.parts.items():
            self.groups[k].append(a)
        self.lights += world.lights
        self.markers += world.markers

    def camera(self, eye, aim, fov=54, roll=0):
        self.eye = eye
        self.aim = aim
        self.fov = fov
        self.roll = roll

    def dolly(self, f, a, b, smooth=0.65):
        u = mix(clamp(f), sm(f), smooth)
        self.camera(
            lerp(a[:3], b[:3], u),
            lerp(a[3:6], b[3:6], u),
            mix(a[6], b[6], u),
            mix(a[7] if len(a) > 7 else 0, b[7] if len(b) > 7 else 0, u),
        )


class Tiles:
    def __init__(self):
        self.keys = {}
        self.pics = {}

    def id(self, k):
        if k not in self.keys:
            self.keys[k] = len(self.keys) + 1
        return self.keys[k]

    def set(self, k, img):
        id = self.id(k)
        if k not in self.pics:
            from PIL import Image

            self.pics[k] = np.ascontiguousarray(
                np.array(img.convert("RGBA").resize((512, 512), Image.Resampling.LANCZOS))[::-1]
            )
        return id


tiles = Tiles()
