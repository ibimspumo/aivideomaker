"""Offline checks for the cinematic-shorts format, with an optional native smoke test."""

import json
import os
import runpy
import subprocess
import sys
import tempfile
import unittest
import wave
from contextlib import closing
from pathlib import Path

import numpy as np
from PIL import Image

import research

ROOT = Path(__file__).resolve().parents[1]
FORMAT = ROOT / "formats/cinematic-shorts"
DEMO = FORMAT / "demo"


class CinematicTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        old = sys.path.copy()
        try:
            cls.cli = runpy.run_path(str(FORMAT / "cli.py"))
            cls.scene = staticmethod(runpy.run_path(str(DEMO / "scene.py"))["scene"])
        finally:
            sys.path[:] = old

    def setUp(self):
        self.temp = Path(self.enterContext(tempfile.TemporaryDirectory()))
        self.edit = self.cli["load_edit"](DEMO)

    def cli_run(self, *args, status=0):
        result = subprocess.run(
            [sys.executable, ROOT / "video.py", "cinematic-shorts", *args],
            cwd=self.temp,
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(result.returncode, status, result.stderr)

    def test_project_is_local_and_never_replaced(self):
        self.cli_run("new", "one egg")
        target = self.temp / "one egg"
        self.assertEqual(self.cli["load_edit"](target), self.edit)
        scene = target / "scene.py"
        scene.write_text("custom")
        self.cli_run("new", "-o", "one egg", status=2)
        self.assertEqual(scene.read_text(), "custom")

    def test_invalid_times_rejected_before_render(self):
        self.edit["shots"][1]["until"] = 0.02
        (self.temp / "edit.json").write_text(json.dumps(self.edit))
        with self.assertRaises(ValueError):
            self.cli["load_edit"](self.temp)
        self.cli_run("still", "--start", "6.4", "-o", "bad.png", status=2)
        self.assertFalse((self.temp / "bad.png").exists())

    def test_cut_boundaries_and_repeatable_motion(self):
        def frame(t):
            return self.cli["compose"](self.scene, self.edit, t).finish()

        cut = frame(1.3)
        np.testing.assert_allclose(cut.eye, self.edit["shots"][1]["from"][:3])
        first = frame(3.24)
        self.assertGreater(len(first.lights), len(cut.lights))
        self.assertGreater(first.parts["cs:shell1"][0, 7], cut.parts["cs:shell1"][0, 7])
        frame(5.5)
        repeat = frame(3.24)
        self.assertEqual(first.parts.keys(), repeat.parts.keys())
        for mesh, data in first.parts.items():
            self.assertTrue(np.isfinite(data).all())
            np.testing.assert_array_equal(data, repeat.parts[mesh])
        self.assertNotIn("head", first.parts)

    def test_caption_window_and_own_sound(self):
        def draw(t):
            return self.cli["caption"](Image.new("RGB", (270, 480)), self.edit, t)

        self.assertIsNone(draw(1.2).getbbox())
        self.assertIsNotNone(draw(0.5).getbbox())
        audio = self.temp / "sound.wav"
        self.cli["synthesize"](audio, self.edit["effects"], 1)
        with wave.open(str(audio), "rb") as stream:
            self.assertEqual(stream.getnframes(), 48000)
            self.assertFalse(any(stream.readframes(9600)))
            self.assertTrue(any(stream.readframes(9600)))

    def test_corpus_is_searchable_and_contains_no_raw_text_tracks(self):
        corpus = FORMAT / "research/references.jsonl"
        with closing(research.connect(self.temp / "study.sqlite")) as db:
            research.load_file(db, "cinematic-shorts", corpus)
            self.assertGreaterEqual(len(research.original_urls(db, "cinematic-shorts")), 24)
            self.assertTrue(list(research.find(db, "cinematic-shorts", "callback", 10)))
        for line in corpus.read_text(encoding="utf-8").splitlines():
            item = json.loads(line)
            self.assertEqual(item["url"], f"https://www.tiktok.com/@{item['creator']}/video/{item['id']}")
            self.assertFalse({"comments", "transcripts"} & item.keys())
            self.assertTrue(any(e["kind"] == "hook" for e in item["events"]))
            for event in item["events"]:
                self.assertTrue(0 <= event["start"] < item["duration"])

    @unittest.skipUnless(os.getenv("AV_GPU_TESTS") == "1", "requires native GPU and FFmpeg")
    def test_native_still_and_excerpt(self):
        self.cli_run("still", "--start", "3.85", "--width", "180", "-o", "chick.png")
        with Image.open(self.temp / "chick.png") as image:
            self.assertEqual(image.size, (180, 320))
            self.assertGreater(np.asarray(image).std(), 20)
        self.cli_run("render", "--start", "3.1", "--duration", "0.2", "--width", "180", "-o", "sample.mp4")
        streams = json.loads(
            subprocess.check_output(
                [
                    "ffprobe",
                    "-v",
                    "error",
                    "-show_streams",
                    "-of",
                    "json",
                    self.temp / "sample.mp4",
                ]
            )
        )["streams"]
        video, audio = streams
        self.assertEqual(video["nb_frames"], "6")
        self.assertEqual(audio["codec_name"], "aac")
        self.assertAlmostEqual(float(audio["duration"]), 0.2, places=2)
