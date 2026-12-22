"""Check timing and geometry without a GPU. Opt into the final projection test."""

import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from dataclasses import replace
from unittest.mock import patch

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
FORMAT = ROOT / "formats/marble-music"
with patch.object(sys, "path", [str(FORMAT), *sys.path]):
    import score
    import track
    from visuals import overlay


class MarbleTests(unittest.TestCase):
    def setUp(self):
        self.song = score.load(FORMAT / "demo.json")
        self.path = track.Track(self.song)

    def test_exact_contacts_and_seek(self):
        for pad in reversed(self.path.pads):
            np.testing.assert_allclose(self.path.position(pad.time), pad.point)
            for delta in (-0.00001, 0.00001):
                self.assertGreater(self.path.position(pad.time + delta)[1], pad.point[1])
        for a, b in self.path.turns:
            np.testing.assert_allclose(track.turn(a, b, 0), a.point)
            np.testing.assert_allclose(track.turn(a, b, 1), b.point, atol=1e-8)
            curves = np.array(list(track.rails(a, b))).reshape(2, -1, 3)
            for u, pair in zip(
                np.linspace(0.2, 0.8, curves.shape[1]), curves.transpose(1, 0, 2), strict=True
            ):
                dist = np.linalg.norm(pair - self.path.position(a.time + u * (b.time - a.time)), axis=1)
                np.testing.assert_allclose(dist, track.RADIUS + track.WIRE)

    def test_chamber_and_text(self):
        audio = score.synthesize(replace(self.song, arrangement="chamber"))
        self.assertEqual(audio.shape, (12 * score.RATE, 2))
        self.assertTrue(np.all(np.isfinite(audio)))
        frame = np.zeros((480, 270, 3), np.uint8)
        self.assertIs(overlay(frame, self.song, 1, "clean", []), frame)
        for mode in ("countdown", "timeline", "solo"):
            first = overlay(frame, self.song, 1, mode, [2020, 2010, 2000])
            last = overlay(frame, self.song, 11, mode, [2020, 2010, 2000])
            self.assertTrue(first.any())
            self.assertFalse(np.array_equal(first, last))

    def test_new_and_invalid_years(self):
        with tempfile.TemporaryDirectory() as tmp:
            project = Path(tmp) / "melody"
            cli = [sys.executable, ROOT / "video.py", "marble-music"]
            subprocess.run([*cli, "new", project], check=True, capture_output=True)
            data = json.loads((project / "score.json").read_text())
            data.update(mode="timeline", years=[2019])
            (project / "score.json").write_text(json.dumps(data))
            result = subprocess.run([*cli, "still", project], capture_output=True)
            self.assertNotEqual(result.returncode, 0)
            self.assertIn(b"Timeline needs", result.stderr)

    @unittest.skipUnless(os.environ.get("AV_GPU_TESTS"), "OpenGL 4.3")
    def test_native_still(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "music.png"
            subprocess.run(
                [
                    sys.executable,
                    ROOT / "video.py",
                    "marble-music",
                    "still",
                    "--width",
                    "270",
                    "--at",
                    "1.25",
                    "-o",
                    out,
                ],
                check=True,
                capture_output=True,
            )
            with Image.open(out) as image:
                self.assertEqual(image.size, (270, 480))
                self.assertGreater(np.asarray(image).std(), 20)
