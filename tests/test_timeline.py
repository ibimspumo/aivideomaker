import json
from pathlib import Path
import tempfile
import unittest

from town import FORMAT, Timeline


class TimelineTests(unittest.TestCase):
    def plan(self, **data):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "edit.json"
            path.write_text(json.dumps(data), encoding="utf-8")
            return Timeline(path)

    def test_fractional_ticks_and_cut(self):
        plan = self.plan(shots=[["race", 610, 700], ["jump", 404, 435]])
        self.assertEqual(plan.length, 121)
        self.assertEqual(plan.locate(89.5)[1], 699.5)
        self.assertEqual(plan.locate(90)[1], 404)
        with self.assertRaises(ValueError):
            plan.locate(121)

    def test_presets_build_worlds_without_private_media(self):
        from timeline import PRESETS

        for name, (start, end) in PRESETS.items():
            with self.subTest(preset=name):
                shot = self.plan(shots=[[name, start, end]]).shots[0]
                for tick in (start, end - 0.5):
                    world = shot.scene(tick)
                    self.assertGreater(world.fov, 0)
                    self.assertTrue(world.scene)

    def test_bad_edits(self):
        for shots in ([], [["opening", 0, 188]], [["race", 600, 700]], [["jump", 435, 435]]):
            with self.subTest(shots=shots), self.assertRaises(ValueError):
                self.plan(shots=shots)
        for cues in ([[0, 20, "hey"], [19, 25, "now"]], [[0, 31, "late"]]):
            with self.assertRaises(ValueError):
                self.plan(shots=[["opening", 0, 30]], captions=cues)

    def test_demo_length(self):
        plan = Timeline(FORMAT / "demo.json")
        self.assertEqual(plan.length, 238)
        self.assertIsNone(plan.audio)
        self.assertIsNone(plan.logo)
