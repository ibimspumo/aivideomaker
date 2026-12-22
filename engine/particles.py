"""Reproducible, time-addressable particle emitters. No frame or renderer state."""

from collections.abc import Callable, Iterator
from dataclasses import dataclass
from functools import lru_cache
from math import cos, expm1, floor, isfinite, pi, sin, sqrt
from random import Random

Vec3 = tuple[float, float, float]


@dataclass(frozen=True)
class Particle:
    kind: str
    position: Vec3
    size: float
    tail: Vec3 | None = None
    rotation: Vec3 = (0, 0, 0)


@dataclass(frozen=True)
class _Style:
    velocity: Vec3
    spread: Vec3
    gravity: float
    lifetime: float
    drag: float
    size: float


# Vertical rain and leaves enter the volume near their terminal speed.
_STYLES = {
    "rain": _Style((0, -20, 0), (0.09, 3, 0.1), 2, 0.95, 4, 0.013),
    "dust": _Style((0, 0.06, 0), (0.21, 0.17, 0.22), 0, 5, 1.3, 0.026),
    "leaf": _Style((0, -1.7, 0), (0.74, 0.37, 0.53), 0.14, 8, 2, 0.19),
    "spark": _Style((0, 6, 0), (3.3, 3, 3.3), 27, 1.2, 1.7, 0.032),
}


def _impact(height, vy, gravity):
    if gravity == 0:
        return -height / vy if vy < 0 else float("inf")
    return (vy + sqrt(vy * vy + 2 * gravity * height)) / gravity


@dataclass(frozen=True)
class _Flight:
    origin: Vec3
    velocity: Vec3
    phase: float
    size: float
    impact: float


@dataclass(frozen=True)
class Emitter:
    kind: str
    origin: Vec3
    extent: Vec3
    rate: float
    seed: int = 0
    wind: tuple[float, float] = (0, 0)
    ground: float = 0
    start: float = -float("inf")
    stop: float = float("inf")
    shutter: float = 1 / 85

    def __post_init__(self):
        # Also accept coordinate lists from JSON. Cache keys must remain immutable.
        for field in ("origin", "extent", "wind"):
            object.__setattr__(self, field, tuple(getattr(self, field)))
        if self.kind not in _STYLES:
            raise ValueError(f"Unknown emitter {self.kind!r}")
        if len(self.origin) != 3 or len(self.extent) != 3 or len(self.wind) != 2:
            raise ValueError("Expected 3D origin, 3D extent and horizontal wind")
        values = (*self.origin, *self.extent, *self.wind, self.ground, self.rate, self.shutter)
        if (
            not all(map(isfinite, values))
            or self.rate <= 0
            or self.shutter <= 0
            or not self.stop > self.start
        ):
            raise ValueError("Use finite coordinates, positive rate and shutter and a valid time interval")
        if min(self.extent) < 0 or self.origin[1] - self.extent[1] < self.ground:
            raise ValueError("The spawn volume must be above the ground")

    @lru_cache(maxsize=8192)  # noqa: B019 - immutable emitters, bounded shared flight cache
    def _flight(self, index: int):
        # Distinct signed IDs give even pre-roll drops their own trajectory.
        rng = Random(f"{self.seed}:{index}")
        s = _STYLES[self.kind]

        def scatter(base, extent):
            return tuple(b + rng.uniform(-d, d) for b, d in zip(base, extent))

        origin = scatter(self.origin, self.extent)
        velocity = scatter(s.velocity, s.spread)
        impact = _impact(origin[1] - self.ground, velocity[1], s.gravity)
        return _Flight(origin, velocity, rng.random() * 2 * pi, s.size * rng.uniform(0.71, 1.23), impact)

    def _position(self, flight, age):
        s = _STYLES[self.kind]
        x, y, z = flight.origin
        vx, vy, vz = flight.velocity
        wx, wz = self.wind
        # Integrate horizontal velocity approaching wind speed exponentially.
        k = -expm1(-s.drag * age) / s.drag
        x += wx * age + (vx - wx) * k
        z += wz * age + (vz - wz) * k
        y += age * (vy - 0.5 * s.gravity * age)
        if self.kind in ("leaf", "dust"):
            a = flight.phase
            x += 0.24 * (sin(4 * age + a) - sin(a))
            z += 0.17 * (cos(3 * age + a) - cos(a))
        return x, max(self.ground, y), z

    def sample(
        self,
        seconds: float,
        water: Callable[[float, float], float] | None = None,
        covered: Callable[[float, float], bool] | None = None,
    ) -> Iterator[Particle]:
        """Sample at any time. Water returns clearance to the dry bank in world units."""
        style = _STYLES[self.kind]
        if not isfinite(seconds):
            raise ValueError("A finite sample time is required")
        # No integration from earlier frames, even with subframe motion blur.
        lifetime = style.lifetime + (0.34 if self.kind == "rain" and water else 0)
        first = floor((seconds - lifetime) * self.rate)
        last = floor(seconds * self.rate)
        for i in range(first, last + 1):
            born = i / self.rate
            if not self.start <= born < self.stop:
                continue
            age = seconds - born
            if age < 0:
                continue
            flight = self._flight(i)
            if self.kind == "rain" and (covered or age >= flight.impact):
                x, _, z = self._position(flight, flight.impact)
                if covered and covered(x, z):
                    continue
                if age >= flight.impact:
                    dt = age - flight.impact
                    if water and flight.impact < style.lifetime and dt < 0.34:
                        radius = water(x, z)
                        if radius > 0.025:
                            yield from self._splash(x, z, dt, flight, radius)
                    continue
            limit = min(style.lifetime, flight.impact)
            if age >= limit:
                continue
            pos = self._position(flight, age)
            a = flight.phase
            size = flight.size
            if self.kind in ("rain", "spark"):
                if self.kind == "spark":
                    size *= 1 - (age / limit) ** 2
                yield Particle(self.kind, pos, size, self._position(flight, max(age - self.shutter, 0)))
            else:
                size *= min(1, age * 4, (limit - age) * 4)
                angles = (32 * sin(4 * age + a), a * 57.296 + 131 * age, 36 * cos(a + 5 * age))
                yield Particle(self.kind, pos, size, rotation=angles)

    def _splash(self, x, z, dt, flight, clearance):
        # Radial wave stays within the wet polygon, even at a narrow inlet.
        radius = 0.026 + 0.97 * dt
        if radius * 1.04 < clearance:
            yield Particle("ring", (x, self.ground + 0.006, z), radius)
        for j in range(3):
            a = flight.phase + j * 2 * pi / 3
            vy = 1.35 + 0.46 * sin(2 * a)
            dy = dt * (vy - 14 * dt)
            if dy <= 0:
                continue
            distance = 0.86 * dt
            yield Particle(
                "splash", (x + cos(a) * distance, self.ground + dy, z + sin(a) * distance), flight.size * 1.43
            )
