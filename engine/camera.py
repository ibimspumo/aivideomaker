"""Camera, shadow projection and lighting presets shared by 3D formats."""

import math
from math import cos, radians, sin

import numpy as np

from engine.scene import F, I, v, unit


def look(cam, aim, up=(0, 1, 0), roll=0):
    eye = v(*cam)
    d = unit(v(*aim) - eye)
    r = unit(np.cross(d, v(*up)))
    top = unit(np.cross(r, d))
    if roll:
        t = radians(roll)
        r, top = cos(t) * r + sin(t) * top, cos(t) * top - sin(t) * r
    b = I.copy()
    b[:3, :3] = np.stack((r, top, -d))
    b[:3, 3] = -b[:3, :3] @ eye
    return b


def proj(fov, a, n=0.075, f=470.0):
    t = 1 / math.tan(radians(fov / 2))
    return np.array(
        [[t / a, 0, 0, 0], [0, t, 0, 0], [0, 0, (f + n) / (n - f), 2 * n * f / (n - f)], [0, 0, -1, 0]], F
    )


def shadow(w, direction=None):
    sx, sy, sz, width = w.shadow
    center = v(sx, sy, sz)
    sun = unit(v(*(w.sun if direction is None else direction)))
    proj = I.copy()
    proj[0, 0] = proj[1, 1] = 2 / width
    proj[2, 2] = -1 / 128.0
    proj[2, 3] = -1.0
    return proj @ look(center + sun * 128, center)


def write(mat):
    return np.ascontiguousarray(mat.T, dtype="f4").tobytes()


def project(w, aspect=0.5625):
    mat = proj(w.fov, aspect) @ look(w.eye, w.aim, roll=w.roll)
    out = []
    for nm, pos, h, role in w.markers:
        q = mat @ v(*pos, 1)
        if q[3] <= 0:
            continue
        x, y = (q[:2] / q[3]) * v(0.5, -0.5) + 0.5
        sz = h * 0.5 / (q[3] * math.tan(radians(w.fov / 2)))
        out.append([nm, round(float(x), 4), round(float(y), 4), round(float(sz), 4), role])
    return out


METER = {
    "sun": (
        (0.639, 0.693, 0.782),
        (0.396, 0.347, 0.265),
        (0.765, 0.865, 0.98),
        0.006,
        (0.722, 0.919, 1.0),
        (0.144, 0.49, 0.935),
        1.045,
        1.52,
    ),
    "dawn": (
        (0.672, 0.684, 0.742),
        (0.453, 0.36, 0.225),
        (0.99, 0.835, 0.704),
        0.0053,
        (1.0, 0.86, 0.66),
        (0.232, 0.606, 0.965),
        1.045,
        1.6,
    ),
    "room": (
        (0.683, 0.69, 0.76),
        (0.357, 0.315, 0.24),
        (0.89, 0.834, 0.712),
        0.001,
        (0.965, 0.863, 0.772),
        (0.278, 0.606, 0.98),
        1.045,
        1.7,
    ),
    "night": (
        (0.44, 0.489, 0.669),
        (0.166, 0.23, 0.47),
        (0.208, 0.3, 0.581),
        0.009,
        (0.193, 0.236, 0.51),
        (0.054, 0.084, 0.269),
        1.061,
        1.48,
    ),
    "late": (
        (0.347, 0.391, 0.615),
        (0.262, 0.299, 0.455),
        (0.397, 0.389, 0.69),
        0.006,
        (0.387, 0.32, 0.607),
        (0.082, 0.069, 0.28),
        1.025,
        1.45,
    ),
}
