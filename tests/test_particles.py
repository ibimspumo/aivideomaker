"""Particle checks run on CPU, without a renderer or a display."""

from dataclasses import replace
from math import cos, sin, tau
import runpy
import unittest

from engine.particles import Emitter


class ParticleTests(unittest.TestCase):
    def test_seek_and_subframe_replay(self):
        for kind in ("rain", "leaf", "dust", "spark"):
            emitter = Emitter(kind, (0, 6, 0), (2, 1, 1), rate=37, wind=(0.4, 0.2))
            frames = [list(emitter.sample(i / 60)) for i in range(24)]
            self.assertTrue(all(frames))
            for i in reversed(range(0, 24, 2)):
                self.assertEqual(list(emitter.sample((i // 2) / 30)), frames[i])
            self.assertNotEqual(list(replace(emitter, seed=8).sample(0)), frames[0])

    def test_ballistics_wind_and_emission_window(self):
        burst = Emitter("spark", [0, 1, 0], [0, 0, 0], rate=1, start=0, stop=1)
        self.assertEqual(list(burst.sample(-0.1)), [])
        positions = [next(burst.sample(i * 0.1)).position for i in range(3)]
        a, b, c = (p[1] for p in positions)
        self.assertAlmostEqual(a - 2 * b + c, -27 * 0.1**2)
        windy = replace(burst, wind=(4, 0))
        self.assertGreater(next(windy.sample(0.2)).position[0], positions[2][0])
        self.assertEqual(list(burst.sample(1)), [])

    def test_one_drop_can_only_splash_on_water(self):
        rain = Emitter("rain", (0, 6, 0), (0, 0, 0), rate=1, start=0, stop=1, ground=2)
        wet = lambda x, z: 1
        self.assertEqual(list(rain.sample(0.1, wet, lambda x, z: True)), [])
        self.assertEqual(list(rain.sample(0.28, lambda x, z: 0)), [])
        impacts = [p for i in range(40) for p in rain.sample(i / 60, wet)]
        self.assertEqual({p.kind for p in impacts}, {"rain", "splash", "ring"})
        self.assertTrue(all(p.position[1] >= 2 for p in impacts))
        radii = [p.size for p in impacts if p.kind == "ring"]
        self.assertGreater(len(radii), 2)
        self.assertEqual(radii, sorted(radii))
        self.assertEqual(list(rain.sample(0.8, wet)), [])

    def test_ripple_edges_follow_demo_polygons(self):
        from town import FORMAT

        scene = runpy.run_path(str(FORMAT / "showcase/scenes.py"))
        water = scene["water"]
        self.assertEqual(water(0, 0), 0)
        seen = 0
        for i in range(0, 360, 9):
            for p in scene["SHOWERS"].sample(i / 60, water, scene["covered"]):
                if p.kind != "ring":
                    continue
                seen += 1
                x, _, z = p.position
                for j in range(16):
                    a = tau * j / 16
                    self.assertGreater(water(x + p.size * cos(a), z + p.size * sin(a)), 0)
        self.assertGreater(seen, 0)
        for key, fn in scene["SCENES"].items():
            with self.subTest(scene=key):
                self.assertTrue(fn(45.5).finish().parts)

    def test_invalid_emitter(self):
        for kind, rate in (("bad", 10), ("leaf", 0), ("spark", float("inf"))):
            with self.assertRaises(ValueError):
                Emitter(kind, (0, 1, 0), (0, 0, 0), rate)
