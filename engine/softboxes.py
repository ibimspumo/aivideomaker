"""Generate a small linear studio light rig in Radiance HDR format."""

import argparse
from pathlib import Path

import cv2
import numpy as np


def studio(height=512):
    lat = np.pi * (0.5 - (np.arange(height)[:, None] + 0.5) / height)
    lon = np.pi * ((np.arange(height * 2) + 0.5) / height - 1)
    x, y, z = np.broadcast_arrays(np.cos(lat) * np.cos(lon), np.sin(lat), np.cos(lat) * np.sin(lon))
    rgb = np.broadcast_to(np.array([0.055, 0.066, 0.094]), (*x.shape, 3)).copy()
    rgb += np.maximum(y, 0)[..., None] ** 2 * [0.22, 0.29, 0.35]
    rgb += np.maximum(-y, 0)[..., None] * [0.12, 0.099, 0.085]

    def panel(azimuth, elevation, width, height, color):
        a, b = np.radians([azimuth, elevation])
        front = x * np.cos(a) + z * np.sin(a)
        distance = front * np.cos(b) + y * np.sin(b)
        u = np.abs(z * np.cos(a) - x * np.sin(a))
        v = np.abs(y * np.cos(b) - front * np.sin(b))
        cover = np.clip(np.minimum(distance * width - u, distance * height - v) * 75, 0, 1)
        rgb[:] += cover[..., None] * color

    panel(140, 32, 0.48, 0.68, [2.8, 2.4, 1.92])
    panel(14, 12, 0.14, 0.95, [1.45, 2.05, 3.8])
    panel(-90, 48, 1.15, 0.18, [2.2, 2.5, 2.9])
    panel(78, -12, 0.34, 0.08, [0.58, 0.65, 0.79])
    return rgb.astype("f4")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    path = parser.parse_args().output
    if path.suffix.lower() != ".hdr" or path.exists():
        parser.error("Choose a new .hdr file")
    path.parent.mkdir(parents=True, exist_ok=True)
    if not cv2.imwrite(str(path), studio()[:, :, ::-1]):
        raise OSError(path)
