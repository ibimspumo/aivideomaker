"""Quality is independent of the scene and output aspect ratio."""

import json
import math
from dataclasses import dataclass, fields, replace
from pathlib import Path


@dataclass(frozen=True)
class Look:
    lighting: bool = True
    shadows: bool = True
    textures: bool = True
    reflections: bool = False
    ao: bool = True
    bloom: bool = True
    dof: bool = False
    tonemap: bool = True
    reflection_strength: float = 0.85
    shadow_softness: float = 1.0
    plane_y: float = 0.0
    exposure: float = 0.0
    bloom_strength: float = 0.16
    focus_distance: float = 0.0
    aperture: float = 0.08
    fill: float = 0.3
    haze: float = 1.0
    sun_power: float = 1.0
    lamp_power: float = 1.0
    scattering: float = 0.0
    warmth: float = 0.0
    ground_contact: float = 0.0
    environment_strength: float = 1.0
    environment_rotation: float = 0.0
    ambient_power: float = 1.0
    emissive_power: float = 1.0
    lamp_shadows: int = 0
    lamp_scattering: float = 0.0
    sun_azimuth: float | None = None
    sun_elevation: float | None = None
    filmic: bool = False
    shadow_size: int = 2048
    ss: float = 1.0


PRESETS = {
    "draft": Look(shadows=False, textures=False, ao=False, bloom=False, shadow_size=512),
    "studio": Look(),
    "golden": Look(
        dof=True,
        ss=1.5,
        shadow_size=4096,
        shadow_softness=1.2,
        scattering=0.65,
        warmth=0.72,
        haze=1.45,
        fill=0.38,
        aperture=0.052,
        sun_power=1.14,
    ),
    "cinema": Look(
        reflections=True,
        dof=True,
        ss=1.5,
        shadow_size=4096,
        shadow_softness=1.35,
        aperture=0.055,
        lamp_power=1.3,
        bloom_strength=0.2,
    ),
    "high": Look(
        reflections=True,
        dof=True,
        ss=1.5,
        shadow_size=4096,
        shadow_softness=0.8,
        aperture=0.055,
        filmic=True,
        ambient_power=0.52,
        fill=0.18,
        scattering=0.32,
        ground_contact=0.86,
        lamp_shadows=4,
        lamp_scattering=0.22,
        lamp_power=1.25,
        sun_power=1.55,
        bloom_strength=0.25,
    ),
}
LIMITS = {
    "ss": (1, 4),
    "exposure": (-6, 6),
    "plane_y": (-10000, 10000),
    "focus_distance": (0, 10000),
    "reflection_strength": (0, 2),
    "aperture": (0, 1),
    "bloom_strength": (0, 2),
    "shadow_softness": (0, 5),
    "haze": (0, 10),
    "sun_power": (0, 10),
    "lamp_power": (0, 10),
    "fill": (0, 4),
    "scattering": (0, 4),
    "warmth": (-2, 2),
    "ground_contact": (0, 1),
    "environment_strength": (0, 20),
    "environment_rotation": (-360, 360),
    "ambient_power": (0, 5),
    "emissive_power": (0, 10),
    "lamp_scattering": (0, 5),
    "sun_azimuth": (-360, 360),
    "sun_elevation": (0.1, 89.9),
}


def configure(name, file=None, overrides=()):
    values = json.loads(Path(file).read_text("utf-8-sig")) if file else {}
    if not isinstance(values, dict):
        raise TypeError("A look is a JSON object")
    for pair in overrides:
        key, sep, raw = pair.partition("=")
        if not sep:
            raise ValueError("Use --set option=value")
        try:
            values[key] = json.loads(raw)
        except ValueError as exc:
            raise ValueError(f"{key} needs a number, true or false") from exc
    known = {f.name: f.type for f in fields(Look)}
    for key, v in values.items():
        if key not in known:
            raise ValueError(f"Unknown look option {key!r}. Available: {', '.join(known)}")
        if known[key] is bool:
            if type(v) is not bool:
                raise ValueError(f"{key} needs true or false")
        elif key == "lamp_shadows":
            if type(v) is not int or not 0 <= v <= 10:
                raise ValueError("lamp_shadows must be an integer from 0 to 10")
        elif key == "shadow_size":
            if type(v) is not int or v not in (512, 1024, 2048, 4096, 8192):
                raise ValueError("shadow_size must be 512/1024/2048/4096/8192")
        else:
            lo, hi = LIMITS[key]
            if type(v) not in (float, int) or not math.isfinite(v) or not lo <= v <= hi:
                raise ValueError(f"{key} must be in [{lo}, {hi}]")
    return replace(PRESETS[name], **values)
