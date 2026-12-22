"""Edit decisions use 30 ticks per second. Samples at 60 fps use fractional ticks."""

from dataclasses import dataclass
from importlib import import_module
from typing import Callable
import json
from pathlib import Path

import cv2 as cv
import numpy as np
from PIL import Image

import captions
import stickers
from projector import Projector

# Source ticks, end exclusive. Keep these ranges in sync with TOOLS.md.
PRESETS = {
    "opening": (0, 187),
    "play": (187, 345),
    "challenge": (345, 610),
    "race": (610, 829),
    "replay": (829, 1350),
    "reaction": (574, 597),
    "jump": (404, 563),
}


@dataclass(frozen=True)
class Shot:
    name: str
    start: int
    end: int
    offset: int

    scene: Callable


class Timeline:
    def __init__(self, path: Path, scenes=None):
        self.folder = path.parent
        data = json.loads(path.read_text(encoding="utf-8-sig"))
        from performance import compile_tracks

        tracks = compile_tracks(data.get("performances", {}))
        if tracks.keys() & (PRESETS.keys() | (scenes or {}).keys()):
            raise ValueError("Choose distinct names for performances, presets and project scenes")
        scenes = {**tracks, **(scenes or {})}
        self.sound = data.get("sound")
        self.shots = []
        self.length = 0
        for name, start, end in data["shots"]:
            if scenes and name in scenes:
                low, high, scene = 0, 2**31, scenes[name]
            elif name in PRESETS:
                low, high = PRESETS[name]
                scene = import_module(name).frame
            else:
                raise ValueError(f"Unknown preset {name!r}. For project scenes, add --scenes.")
            if not (type(start) is type(end) is int and low <= start < end <= high):
                raise ValueError(f"{name} requires {low} <= start < end <= {high}")
            self.shots.append(Shot(name, start, end, self.length, scene))
            self.length += end - start
        if not self.shots:
            raise ValueError("Empty timeline")
        self.cues = data.get("captions", [])
        last = 0
        for start, end, text, *color in self.cues:
            if not (
                type(start) is type(end) is int
                and last <= start < end <= self.length
                and text.strip()
                and len(color) <= 1
            ):
                raise ValueError(f"Check caption at {start}: {text}")
            last = end
        self.logo = self.folder / data["logo"] if data.get("logo") else None
        self.audio = self.folder / data["audio"] if data.get("audio") else None
        for asset in (self.logo, self.audio):
            if asset and not asset.is_file():
                raise FileNotFoundError(asset)

    def locate(self, tick):
        if not 0 <= tick < self.length:
            raise ValueError(f"Tick outside timeline: {tick}")
        shot = next(s for s in reversed(self.shots) if s.offset <= tick)
        return shot, shot.start + tick - shot.offset


class Renderer:
    def __init__(self, timeline, width, ss=1, settings=None):
        self.plan = timeline
        if settings is None:
            self.gpu = Projector(width, width * 16 // 9, ss, logo=timeline.logo)
        else:
            from native_projector import NativeProjector

            self.gpu = NativeProjector(width, width * 16 // 9, settings, logo=timeline.logo)
        self.clips = {}

    def screen(self, world):
        if "clip" not in world.meta:
            return None
        name, frame = world.meta["clip"]
        path = self.plan.folder / (name + ".mp4")
        if name not in self.clips:
            if not path.is_file():
                raise FileNotFoundError(path)
            self.clips[name] = cv.VideoCapture(str(path))
        cap = self.clips[name]
        if round(cap.get(cv.CAP_PROP_POS_FRAMES)) != frame:
            cap.set(cv.CAP_PROP_POS_FRAMES, frame)
        ok, bgr = cap.read()
        if not ok:
            raise ValueError(f"Missing frame {frame} in {path}")
        return cv.cvtColor(bgr, cv.COLOR_BGR2RGB)

    def picture(self, tick, blur=0, clean=False):
        shot, f = self.plan.locate(tick)
        w = shot.scene(f)
        w.meta.setdefault("time_seconds", f / 30)
        rgb = self.gpu.render(w, self.screen(w))
        shutter = min(0.46, w.meta.get("shutter", 0))
        if blur and shutter and not w.meta.get("clip") and not w.meta.get("impact"):
            result = rgb.astype(np.float32)
            total = 1.0
            for i in range(-blur, blur + 1):
                pos = f + shutter * i / (2 * blur)
                if i == 0 or not shot.start <= pos < shot.end:
                    continue
                other = shot.scene(pos)
                other.meta.setdefault("time_seconds", pos / 30)
                if other.scene != w.scene or other.meta.get("faces") != w.meta.get("faces"):
                    continue
                weight = 1.0 - 0.29 * (i / blur) ** 2
                total += weight
                cv.accumulateWeighted(self.gpu.render(other), result, weight / total)
            rgb = cv.convertScaleAbs(result)
        out = Image.fromarray(rgb)
        if shot.name in ("opening", "play", "challenge", "race", "replay"):
            stickers.streaks(out, f)
        captions.overlay(out, f, w)
        if not clean:
            for start, end, text, *color in self.plan.cues:
                if start <= tick < end:
                    captions.caption(out, tick - start, text, w.meta.get("base", 0.72), *color)
                    break
        return out

    def close(self):
        for cap in self.clips.values():
            cap.release()
        if hasattr(self.gpu, "close"):
            self.gpu.close()
        else:
            self.gpu.ctx.release()
