"""Renderer configuration and opt-in tests on real OpenGL hardware."""

import json
import os
import tempfile
import unittest
from dataclasses import replace
from pathlib import Path

import numpy as np
from PIL import Image

from engine.looks import configure
from engine.materials import Library
from town import FORMAT

# Importing town adds the format-specific modules to the search path.
from stage import World  # isort: skip


class RenderConfig(unittest.TestCase):
    def test_look_precedence(self):
        path = FORMAT / "showcase/rain.json"
        look = configure("high", path, ["shadows=false", "lamp_shadows=2", "ss=1"])
        self.assertFalse(look.shadows)
        self.assertEqual(look.lamp_shadows, 2)
        self.assertEqual(look.plane_y, 0.005)
        self.assertTrue(configure("high").shadows)
        for option in (
            "ss=0",
            "shadows=1",
            "lamp_shadows=1.5",
            "lamp_shadows=11",
            "sun_elevation=90",
            "dof=null",
            "typo=4",
            "exposure=NaN",
        ):
            with self.subTest(option=option), self.assertRaises(ValueError):
                configure("high", None, [option])

    def test_material_inheritance_and_layers(self):
        lib = Library({"plain": 0, "cloth": 3})
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "materials.json"
            path.write_text('{"coat":{"roughness":0.83,"channel":"cloth"}}')
            lib.load(path)
            Image.new("RGB", (4, 3), (30, 130, 50)).save(path.parent / "fabric.png")
            path.write_text(
                json.dumps(
                    {"denim": {"extends": "coat", "albedo_map": "fabric.png", "normal_map": "fabric.png"}}
                )
            )
            lib.load(path)
            table, images = lib.pack(8)
            row = table[lib.indices["denim"]]
            self.assertEqual(lib.channels["denim"], 3)
            self.assertAlmostEqual(row[0], 0.83)
            self.assertEqual(images.shape, (1, 8, 8, 4))
            self.assertEqual(row[13:].tolist(), [0, 0, -1])
            path.write_text('{"a":{},"bad":{"metallic":2}}')
            with self.assertRaises(ValueError):
                lib.load(path)
            self.assertNotIn("a", lib.rows)

    def test_lamp_follows_prop(self):
        prop = World()
        prop.root.light(0, 1, 0, "ffa500", 4, 2)
        w = World()
        w.root.at(5, 3, -7, s=2).paste(prop.finish())
        self.assertEqual(tuple(w.lights[0][0]), (5, 5, -7, 4))


@unittest.skipUnless(os.environ.get("AV_GPU_TESTS") == "1", "Build renderer and set AV_GPU_TESTS=1")
class NativeTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        from native_projector import NativeProjector

        cls.look = configure("studio", None, ["shadow_size=1024", "ao=false", "bloom=false"])
        cls.device = NativeProjector(216, 384, cls.look)
        cls.addClassCleanup(cls.device.close)

    @staticmethod
    def scene(material="road"):
        w = World()
        w.camera((0, 3.8, 8), (0, 0.7, 0), 51)
        w.shadow = (0, 1, 0, 12)
        w.root.box(0, -0.55, 0, 12, 0.1, 15, "eda460", "timber")
        w.root.box(0, -0.025, 0, 12, 0.05, 15, "65949e", material, r=0)
        w.root.box(0.15, 1, -1, 0.88, 2, 1.3, "e84412", "plastic")
        w.root.light(-1.35, 2.4, -2, "ffb961", 9, 2.8)
        return w

    def draw(self, w, **options):
        self.device.settings = replace(self.look, **options)
        return self.device.render(w)

    def test_ground_is_not_a_global_mirror(self):
        w = self.scene()
        a = self.draw(w, reflections=True)
        b = self.draw(w, reflections=False)
        np.testing.assert_array_equal(a, b)
        w = self.scene("water")
        a = self.draw(w, reflections=True)
        b = self.draw(w, reflections=False)
        self.assertGreater(np.count_nonzero(a != b), 500)
        w.meta["time_seconds"] = 0.5
        self.assertGreater(np.count_nonzero(a != self.draw(w, reflections=True)), 500)
        w.meta["time_seconds"] = 0
        np.testing.assert_array_equal(a, self.draw(w, reflections=True))

    def test_local_shadows_reduce_light(self):
        w = self.scene()
        flat = self.draw(w, lamp_shadows=0)
        shade = self.draw(w, lamp_shadows=1)
        self.assertGreater(np.count_nonzero(flat.astype(int) - shade > 5), 100)
        self.assertLessEqual(np.max(shade.astype(int) - flat), 1)
        self.assertTrue(
            np.array_equal(self.draw(w, shadows=False, lamp_shadows=1), self.draw(w, shadows=False))
        )

    def test_sun_and_camera(self):
        w = self.scene()
        original = w.sun
        left = self.draw(w, sun_azimuth=-80, sun_elevation=25)
        right = self.draw(w, sun_azimuth=80, sun_elevation=25)
        self.assertEqual(w.sun, original)
        self.assertGreater(np.count_nonzero(left != right), 500)
        self.assertGreater(np.count_nonzero(self.draw(w, ground_contact=1) != self.draw(w)), 50)
