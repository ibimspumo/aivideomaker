"""Compare the C++ pose with the existing Python runner on the same GPU."""

from pathlib import Path
import ctypes as ct
import json
import sys
import time
from statistics import median

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "output" / "cpp"
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "formats/roblox-in-this-town/engine"))
from cast import headwear, outfit, sleeve, pants, recipe
from art import face
from stage import Node, World
from street import runner, setstreet
from projector import Projector


def native_pose():
    dll = OUT / ("runner.dll" if sys.platform == "win32" else "runner.so")
    fn = ct.CDLL(str(dll)).run_pose
    fn.restype = None
    fn.argtypes = [ct.c_double] * 3 + [
        np.ctypeslib.ndpointer(np.float32, shape=(6, 4, 4), flags="C_CONTIGUOUS")
    ]
    return fn


def build(frame, native=None):
    world = World()
    distance = frame * 0.39
    if not native:
        runner(world.root, "hero", frame, 0, 0, 0, distance=distance)
    else:
        mats = np.empty((6, 4, 4), np.float32)
        native(frame, distance, 19, mats)
        body, head, left, right, leg1, leg2 = [Node(world, m) for m in mats]
        body.paste(outfit("hero"))
        head.draw("head", 0, 0, 0, 1, 1, 1, recipe("hero")[1], "face", tex=face("smug", False, 0, False))
        head.paste(headwear("hero", False))
        for arm, leg in ((left, leg1), (right, leg2)):
            arm.paste(sleeve("hero"))
            leg.paste(pants("hero"))
    return world.finish()


def run():
    native = native_pose()
    ticks = [i / 2 for i in range(120)]
    error = 0.0
    for f in ticks:
        a, b = build(f).parts, build(f, native).parts
        assert a.keys() == b.keys()
        for mesh, data in a.items():
            np.testing.assert_array_equal(data[:, 12:], b[mesh][:, 12:])
            error = max(error, float(abs(data[:, :12] - b[mesh][:, :12]).max()))
    assert error < 1e-4
    timings = {"python": [], "cpp": []}
    for _ in range(5):
        for name, fn in [("python", None), ("cpp", native)]:
            start = time.perf_counter()
            for f in ticks:
                build(f, fn)
            timings[name].append((time.perf_counter() - start) * 1000 / len(ticks))
    gpu = Projector(270, 480, 1.5)
    board = Image.new("RGB", (1080, 960))
    diffs = []
    for j, f in enumerate((0, 6.5, 12, 23)):
        pair = []
        for i, fn in enumerate((None, native)):
            w = setstreet(f, "Sprint", gates=False, cars=False)
            w.extend(build(f, fn))
            w.camera((2.8, 4.2, 10.8), (0, 2.9, 0), 51)
            rgb = gpu.render(w).copy()
            board.paste(Image.fromarray(rgb), (270 * j, 480 * i))
            pair.append(rgb.astype(int))
        diffs.append(float(abs(pair[0] - pair[1]).mean()))
    board.save(OUT / "poses.png")
    result = dict(
        poses=len(ticks),
        max_transform_error=error,
        mean_rgb_error=diffs,
        actor_build_ms={k: median(v) for k, v in timings.items()},
        gpu=gpu.ctx.info["GL_RENDERER"],
    )
    print(json.dumps(result, indent=2))
    (OUT / "results.json").write_text(json.dumps(result, indent=2), "utf8")


if __name__ == "__main__":
    run()
