"""Check reusable rigs without a GPU, network or audio downloads."""

import json
from pathlib import Path
import tempfile
import unittest

import numpy as np

from town import FORMAT, Timeline

from performance import ACTIONS, ROLES, SETS, compile_tracks, motion, perform, validate
from stage import World


class PerformanceTests(unittest.TestCase):
    def test_seek_and_replay(self):
        plan = Timeline(FORMAT / "performance.json")
        self.assertEqual(plan.length, 144)
        scene = plan.shots[0].scene
        first = scene(79.5).finish()
        scene(122)
        same = scene(79.5).finish()
        for name, instances in first.parts.items():
            np.testing.assert_array_equal(instances, same.parts[name])
        self.assertEqual(first.meta["faces"], same.meta["faces"])
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "edit.json"
            edit = json.loads((FORMAT / "performance.json").read_text())
            edit["shots"].append(["stop", 54, 78])
            path.write_text(json.dumps(edit))
            self.assertEqual(Timeline(path).locate(144.5)[1], 54.5)

    def test_root_motion_and_brake(self):
        actions = [["walk", 25, 2.8], ["run", 30, 9.2], ["brake", 14, 2], ["jump", 29, 0, 1.15]]
        at = lambda t: motion(actions, t)[0]
        self.assertEqual(at(0), 0)
        self.assertAlmostEqual(at(55), 12)
        self.assertAlmostEqual(at(69), 14)
        self.assertGreater(at(56) - at(55), at(69) - at(68))
        self.assertAlmostEqual(at(100), 14)
        self.assertAlmostEqual(motion(actions, 69 + 29 * 0.49)[1], 1.15)
        self.assertAlmostEqual(motion(actions, 98)[1], 0)

    def test_every_role_has_anchors(self):
        for model in ROLES:
            with self.subTest(model=model):
                w = World()
                rig = perform(
                    w.root,
                    {
                        "model": model,
                        "yaw": 90,
                        "actions": [["run", 30, 12]],
                        "speak": [[0, 22]],
                        "blink": [[15, 18]],
                    },
                    15,
                )
                self.assertEqual(len(rig["hand"]), 2)
                self.assertEqual(len(rig["legs"]), 2)
                self.assertAlmostEqual(rig["root"].pos()[0], 6)
                self.assertTrue(w.meta["faces"][0][-1])
                self.assertGreater(w.meta["faces"][0][-2], 0)

    def test_gestures_and_sets(self):
        for name in ACTIONS:
            a = {"model": "hero", "actions": [[name, 30]]}
            validate({"actors": [a]})
            for t in (0, 10.5, 29.5, 31):
                self.assertTrue(np.isfinite(perform(World().root, a, t)["head"].pos()).all())
        for s in SETS:
            scene = compile_tracks({"test": {"set": s, "actors": [{"model": "kevin"}]}})["test"]
            self.assertIn("box", scene(1).finish().parts)

    def test_bad_tracks(self):
        for invalid in [
            {"model": -1},
            {"model": "kevin", "actions": [["walk", 12]]},
            {"model": "hero", "actions": [["typo", 1]]},
            {"model": "hero", "face": [[10, "smile"], [9, "wink"]]},
            {"model": "mayor", "look": [[1, 2]]},
            {"model": "gran", "speak": [[15, 15]]},
        ]:
            with self.subTest(actor=invalid), self.assertRaises(ValueError):
                validate({"actors": [invalid]})
