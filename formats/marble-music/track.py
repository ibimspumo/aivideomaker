"""Build the track once. All lengths are world units and all times are seconds."""

import math
from bisect import bisect_right
from dataclasses import dataclass

import numpy as np

RADIUS = 0.335
SPREAD = 0.135
WIRE = 0.034
SUPPORT = math.sqrt((RADIUS + WIRE) ** 2 - SPREAD**2)


@dataclass(frozen=True)
class Pad:
    time: float
    x: float
    y: float
    section: int
    note: int
    index: int

    @property
    def point(self):
        return np.array([self.x, self.y + RADIUS, 0.0])


def turn(a, b, u):
    """Hairpin with short free flights to and from the two rails."""
    direction = (-1) ** a.section
    point = a.point * (1 - u) + b.point * u
    point[0] += direction * 2.12 * math.sin(math.pi * u)
    point[1] += (b.y - a.y) * (u * u * (3 - 2 * u) - u)
    point[2] += 0.54 * math.sin(2 * math.pi * u)
    if u < 0.2 or u > 0.8:
        phase = min(u, 1 - u) * 5
        point[1] += 1.65 * phase * (1 - phase)
    return point


def rails(a, b):
    """Sweep both polished runners under the same curve sampled by the ball."""
    for side in (-1, 1):
        for u in np.linspace(0.2, 0.8, 41):
            point = turn(a, b, u)
            tangent = turn(a, b, u + 0.0001) - turn(a, b, u - 0.0001)
            tangent /= np.linalg.norm(tangent)
            across = np.cross(tangent, [0, 1, 0])
            across /= np.linalg.norm(across)
            normal = np.cross(across, tangent)
            yield point - normal * SUPPORT + side * SPREAD * across


class Track:
    def __init__(self, score):
        self.pads = []
        self.turns = []
        x = y = 0
        for i, section in enumerate(score.sections):
            for j, hit in enumerate(section.hits):
                if j:
                    previous = section.hits[j - 1]
                    x += (-1) ** i * max(1.02, 3.65 * (hit.time - previous.time))
                    y += -0.36 + 0.023 * max(-6, min(6, hit.midi - previous.midi))
                elif i:
                    y -= 3.85
                pad = Pad(hit.time, x, y, i, hit.midi, j)
                if i and not j:
                    self.turns.append((self.pads[-1], pad))
                self.pads.append(pad)
        self.times = [a.time for a in self.pads]
        self.end = score.duration

    def position(self, t, bounce=True):
        index = bisect_right(self.times, t) - 1
        if index < 0:
            dt = t - self.times[0]
            return self.pads[0].point + [dt * 3.6, -dt * 3.4, 0]
        a = self.pads[index]
        if index == len(self.pads) - 1:
            dt = t - a.time
            # The last pad catches the marble after a series of smaller rebounds.
            for length in (0.32, 0.18, 0.09, 0.05):
                if dt < length:
                    return a.point + [0, 21 * dt * (length - dt) if bounce else 0, 0]
                dt -= length
            return a.point
        b = self.pads[index + 1]
        span = b.time - a.time
        u = (t - a.time) / span
        if a.section != b.section:
            return turn(a, b, u)
        point = a.point * (1 - u) + b.point * u
        # A constant downward acceleration per flight, with the next note as target.
        if bounce:
            point[1] += min(5.9, 1.45 + 15.0 * span**2) * u * (1 - u)
        return point

    def follow(self, t):
        # A centred shutter over the path keeps musical subdivisions out of the camera.
        return np.mean([self.position(t + i * 0.045, False) for i in range(-4, 8)], axis=0)
