"""Map a procedural scene to the shared C++ renderer."""

from dataclasses import replace
from math import atan2, cos, hypot, radians, sin

import cv2
import numpy as np
from PIL import Image
from engine.camera import METER, look, proj, shadow
from engine.scene import G, materials, tiles, unit, v

from engine.device import Device, Frame, LIB


class NativeProjector:
    def __init__(self, width, height, settings, logo=None, *, layers=320, ink=False):
        self.width, self.height = width, height
        self.settings = settings
        self.meshes = {}
        self.loaded = set()
        if not LIB.is_file():
            from engine.build import main as build

            build()
        self.device = Device(
            round(width * settings.ss), round(height * settings.ss), settings.shadow_size, layers=layers, ink=ink
        )
        self.ctx = self.device.ctx
        try:
            self.device.materials(*materials.pack())
            if logo:
                with Image.open(logo) as im:
                    self.device.image(np.asarray(im.convert("RGBA").convert("RGBa")), logo=True)
        except Exception:
            self.close()
            raise

    def close(self):
        self.device.close()

    def render(self, w, video=None):
        if w.raw or w.groups:
            w.finish()
        settings = self.settings
        instances = {}
        for name, raw in w.parts.items():
            if not len(raw):
                continue
            if name not in self.meshes:
                self.meshes[name] = self.device.mesh(G[name], name in ("soft", "bevel"), name != "tile")
            instances[self.meshes[name]] = raw
        for name, pixels in tiles.pics.items():
            if name not in self.loaded:
                self.device.tile(tiles.id(name), pixels)
                self.loaded.add(name)
        # Animated textures belong to this frame, including when seeking out of order.
        for layer, pixels in w.meta.get("dynamic_tiles", {}).items():
            self.device.tile(layer, pixels)
        if video is not None:
            self.device.image(video)
        view = look(w.eye, w.aim, roll=w.roll)
        projection = proj(w.fov, self.width / self.height)
        f = Frame()
        f.timeSeconds = w.meta.get("time_seconds", 0.0)
        f.vp[:] = (projection @ view).ravel()
        sun = w.sun
        if settings.sun_azimuth is not None or settings.sun_elevation is not None:
            x, y, z = sun
            a = atan2(x, z) if settings.sun_azimuth is None else radians(settings.sun_azimuth)
            e = atan2(y, hypot(x, z)) if settings.sun_elevation is None else radians(settings.sun_elevation)
            sun = (sin(a) * cos(e), sin(e), cos(a) * cos(e))
        f.lightVP[:] = shadow(w, sun).ravel()
        f.vrot[:] = view[:3, :3].ravel()
        f.ft[:] = (1 / projection[0, 0], 1 / projection[1, 1])
        f.cam[:] = w.eye
        f.sun[:] = unit(v(*sun))
        values = METER[w.hue]
        if "dusk" in w.meta:
            t = w.meta["dusk"]
            values = [
                np.asarray(a) * (1 - t) + np.asarray(b) * t for a, b in zip(METER["sun"], METER["late"])
            ]
        ambient, key, fog, atmos, sky, high, grade, ao = values
        f.ambient[:] = ambient
        f.key[:] = np.asarray(key) * settings.sun_power
        f.fog[:] = fog
        f.sky[:] = sky
        f.high[:] = high
        f.atmosphere = atmos * settings.haze
        f.grade = grade
        f.aoStrength = ao
        f.shadowWidth = w.shadow[3]
        f.groundCenter[:] = w.shadow[0], w.shadow[2]
        f.videoFlux = w.meta.get("videoFlux", 1)
        f.nearZ, f.farZ = 0.075, 470.0
        f.indoors = w.hue in ("room", "night")
        f.afterDark = w.hue in ("late", "night")
        for i, (source, color) in enumerate(w.lights[:10]):
            f.lamps[8 * i : 8 * i + 4] = source
            f.lamps[8 * i + 4 : 8 * i + 8] = color
            f.lamps[8 * i + 7] *= settings.lamp_power
        f.lampCount = min(10, len(w.lights))
        if not settings.focus_distance:
            distance = w.meta.get("focus", np.linalg.norm(np.asarray(w.eye) - w.aim))
            settings = replace(settings, focus_distance=distance)
        rgb = self.device.draw(f, settings, instances)
        if settings.ss != 1:
            rgb = cv2.resize(rgb, (self.width, self.height), interpolation=cv2.INTER_AREA)
        return rgb
