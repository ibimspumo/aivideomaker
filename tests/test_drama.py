"""Character Drama contract, deterministic scene and opt-in native smoke tests."""

import importlib.util
import json
import os
import subprocess
import sys
import tempfile
import unittest
import wave
from pathlib import Path
from unittest.mock import patch

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
FORMAT = ROOT / "formats/character-drama"
spec = importlib.util.spec_from_file_location("drama_cli", FORMAT / "cli.py")
drama = importlib.util.module_from_spec(spec)
with patch.object(sys, "path", sys.path.copy()):
    spec.loader.exec_module(drama)


class DramaTests(unittest.TestCase):
    def setUp(self):
        self.data = json.loads((FORMAT / "demo.json").read_text("utf8"))
        self.work = Path(self.enterContext(tempfile.TemporaryDirectory()))

    def invoke(self, *args, code=0):
        proc = subprocess.run(
            [sys.executable, ROOT / "video.py", "character-drama", *args],
            cwd=self.work,
            capture_output=True,
            check=False,
        )
        self.assertEqual(proc.returncode, code, proc.stderr)

    def test_new_preserves_edited_project(self):
        self.invoke("new", "test project")
        edit = self.work / "test project/edit.json"
        self.assertEqual(json.loads(edit.read_text("utf8")), self.data)
        edit.write_text("{}")
        self.invoke("new", "test project", code=2)
        self.assertEqual(edit.read_text(), "{}")

    def test_time_and_invalid_data(self):
        self.assertEqual(drama.validate(self.data), 8)
        for obj, key, bad in (
            (self.data["set"], "doors", [[0, 2]]),
            (self.data["shots"][1], "until", 0.9),
            (self.data["shots"][1], "speaker", "ghost"),
            (self.data["shots"][1], "lines", [[2, "late"]]),
            (self.data["cast"]["Gast"], "copy", "Gast"),
            (self.data["cast"]["Lio"], "coat", "zz0000"),
        ):
            with self.subTest(key=key), patch.dict(obj, {key: bad}), self.assertRaises(ValueError):
                drama.validate(self.data)

    def test_seek_and_text(self):
        self.data["shots"][1]["lines"] = [[0.25, "*DREI?"], [0.98, ""]]
        a, first = drama.stage(self.data, 1.5)
        self.assertEqual(first, self.data["shots"][1]["caption"])
        self.assertEqual(drama.stage(self.data, 1.75)[1], "*DREI?")
        self.assertEqual(drama.stage(self.data, 2.52)[1], "")
        open_set, _ = drama.stage(self.data, 6.3)
        b, _ = drama.stage(self.data, 1.5)
        a.finish()
        b.finish()
        open_set.finish()
        self.assertIn("adult_face", a.parts)
        self.assertNotIn("head", a.parts)
        self.assertFalse(np.array_equal(a.parts["adult_face"], open_set.parts["adult_face"]))
        for key, vertices in a.parts.items():
            np.testing.assert_array_equal(vertices, b.parts[key])
            self.assertTrue(np.isfinite(vertices).all())

    def test_original_sound(self):
        path = self.work / "sound.wav"
        drama.soundtrack(path, 8, self.data["cues"])
        with wave.open(str(path)) as audio:
            self.assertEqual(audio.getnframes(), 48000 * 8)
            waveform = np.frombuffer(audio.readframes(audio.getnframes()), dtype="<i2")
        self.assertGreater(waveform.max(), 1000)
        self.assertLess(waveform.max(), 32767)

    def test_evidence_has_permalinks_and_times(self):
        records = [
            json.loads(line)
            for line in (FORMAT / "research/references.jsonl").read_text("utf8").splitlines()
        ]
        ids = {row["id"] for row in records}
        self.assertEqual(len(ids), len(records))
        self.assertTrue(
            {"7721494362252709159", "7712062632777305383", "7721498345570684199", "7717712068106898710"}
            <= ids
        )
        for row in records:
            self.assertEqual(row["url"], f"https://www.tiktok.com/@{row['creator']}/video/{row['id']}")
            self.assertFalse({"transcripts", "comments"} & row.keys())
            self.assertTrue(row["events"])
            for event in row["events"]:
                self.assertTrue(0 <= event["start"] < row["duration"])

    @unittest.skipUnless(os.getenv("AV_GPU_TESTS") == "1", "needs native renderer and FFmpeg")
    def test_movie_and_still(self):
        self.invoke("still", "--time", "2.15", "--width", "180", "-o", "a.png")
        with Image.open(self.work / "a.png") as im:
            self.assertEqual(im.size, (180, 320))
            self.assertTrue(im.getextrema()[0][1] > 170)
        drama.soundtrack(self.work / "test.wav", 0.25, [[0.02, "pulse"]])
        self.invoke("render", "--voice", "test.wav", "--width", "180", "--fps", "2", "-o", "test.mp4")
        probe = subprocess.check_output(
            ["ffprobe", "-v", "error", "-show_streams", "-of", "json", self.work / "test.mp4"]
        )
        video, audio = json.loads(probe)["streams"]
        self.assertEqual((video["codec_name"], video["nb_frames"]), ("h264", "16"))
        self.assertEqual(audio["codec_name"], "aac")
        self.assertAlmostEqual(float(audio["duration"]), 8, places=1)
