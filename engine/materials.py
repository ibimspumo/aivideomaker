"""Named, independently configurable surfaces for instanced geometry."""

import json
import math
from pathlib import Path

import numpy as np
from PIL import Image

DEFAULTS = {
    "roughness": 0.6,
    "metallic": 0.0,
    "specular": 1.0,
    "ior": 1.5,
    "transmission": 0.0,
    "emission": 0.0,
    "clearcoat": 0.0,
    "sheen": 0.0,
    "planar": 0.0,
    "water": False,
    "waves": 0.0,
    "normal_strength": 1.0,
    "tiling": 1.0,
}
RANGES = {
    "ior": (1.0, 3.0),
    "specular": (0.0, 2.0),
    "emission": (0.0, 50.0),
    "waves": (0.0, 5.0),
    "normal_strength": (0.0, 5.0),
    "tiling": (0.001, 1000.0),
}
MAPS = ("albedo_map", "normal_map", "orm_map")


class Library:
    def __init__(self, channels):
        self.base = dict(channels)
        self.channels = dict(channels)
        self.rows = {}
        self.indices = {}

    def load(self, path):
        path = Path(path)
        specs = json.loads(path.read_text("utf-8-sig"))
        if not isinstance(specs, dict):
            raise TypeError(f"{path} must map material names to properties")
        pending = {}
        channels = {}
        for name, params in specs.items():
            if not name or not isinstance(params, dict):
                raise ValueError(f"Bad material definition: {name}")
            params = dict(params)
            base = params.pop("extends", name)
            if not isinstance(base, str) or (base != name and base not in self.rows and base not in pending):
                raise ValueError(f"Unknown preset {base}")
            props = pending.get(base, self.rows.get(base, {})).copy()
            channel = params.pop("channel", channels.get(base, self.channels.get(base, self.base["plain"])))
            if isinstance(channel, str):
                if channel not in self.base:
                    raise ValueError(f"Unknown surface channel {channel}")
                channel = self.base[channel]
            elif "channel" in specs[name]:
                raise ValueError("Surface channel must be a name")
            channels[name] = channel
            for key, number in params.items():
                if key in MAPS:
                    if number is None:
                        props.pop(key, None)
                        continue
                    if not isinstance(number, str):
                        raise ValueError(f"{name}.{key} needs a file name")
                    image = (path.parent / number).resolve()
                    if not image.is_file():
                        raise FileNotFoundError(image)
                    props[key] = image
                    continue
                if key not in DEFAULTS:
                    raise ValueError(f"Unknown property {name}.{key}")
                if key == "water":
                    if type(number) is not bool:
                        raise ValueError(f"{name}.water needs a boolean")
                else:
                    lo, hi = RANGES.get(key, (0, 1))
                    if (
                        type(number) not in (int, float)
                        or not math.isfinite(number)
                        or not lo <= number <= hi
                    ):
                        raise ValueError(f"{name}.{key} must be in [{lo}, {hi}]")
                props[key] = number
            pending[name] = props
        self.channels.update(channels)
        self.rows.update(pending)
        self.indices = {name: i for i, name in enumerate(self.rows, 1)}

    def pack(self, size=512):
        table = np.zeros((len(self.rows) + 1, 16), dtype="f4")
        layers = {}
        for name, props in self.rows.items():
            row = table[self.indices[name]]
            row[:13] = [props.get(k, v) for k, v in DEFAULTS.items()]
            row[13:] = -1
            for column, key in enumerate(MAPS, 13):
                if key in props:
                    row[column] = layers.setdefault(props[key], len(layers))
        images = np.empty((len(layers), size, size, 4), dtype="u1")
        for path, index in layers.items():
            with Image.open(path) as src:
                pixels = src.convert("RGBA").resize((size, size), Image.Resampling.LANCZOS)
                images[index] = np.asarray(pixels)[::-1]
        return table, images
