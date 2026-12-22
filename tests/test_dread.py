"""Exercise the stand-alone CLI and generic layer renderer without a GPU."""

import json
import shutil
import subprocess
import sys
import tempfile
import unittest
import wave
from pathlib import Path

import numpy as np
from PIL import Image

from engine.story2d import Stage, duration
from engine.story2d.audio import soundtrack

ROOT = Path(__file__).resolve().parents[1]
FORMAT = ROOT / "formats" / "dread-archives"


class DreadTests(unittest.TestCase):
    def setUp(self):
        self.project = (
            Path(self.enterContext(tempfile.TemporaryDirectory())) / "new story"
        )

    def cli(self, *args, code=0):
        proc = subprocess.run(
            [sys.executable, FORMAT / "cli.py", *args],
            cwd=self.project.parent,
            check=False,
            capture_output=True,
            text=True,
        )
        self.assertEqual(proc.returncode, code, proc.stderr)

    def test_create_once_and_still(self):
        self.cli("new", self.project)
        story = self.project / "story.json"
        self.assertEqual(story.read_bytes(), (FORMAT / "demo.json").read_bytes())
        out = self.project / "still.png"
        self.cli("still", self.project, "--width", "180", "--time", "34", "-o", out)
        with Image.open(out) as image:
            self.assertEqual(image.size, (180, 320))
            self.assertGreater(np.asarray(image).std(), 20)
        story.write_text("protected")
        self.cli("new", self.project, code=2)
        self.assertEqual(story.read_text(), "protected")

    def test_timing_and_layers(self):
        with self.assertRaises(ValueError):
            Stage(181)
        self.project.mkdir()
        Image.new("RGB", (20, 20), "red").save(self.project / "plate.png")
        book = {
            "shots": [
                {"seconds": 1, "layers": [{"image": "plate.png"}]},
                {
                    "seconds": 2,
                    "layers": [{"image": "plate.png", "rect": [0, 0, 20, 20]}],
                },
            ]
        }
        stage = Stage(90)
        self.assertEqual(duration(book, {}), 3)

        def frame(t):
            return stage.frame(book, t, {}, self.project)

        a = frame(0)
        self.assertGreater(a[80, 45, 0], 200)
        self.assertLess(frame(1)[80, 45, 0], 50)
        self.assertTrue(np.array_equal(a, frame(0)))
        with self.assertRaises(ValueError):
            frame(3)
        book["shots"][0]["lines"] = [[1, "too late"]]
        with self.assertRaises(ValueError):
            duration(book, {})

    def test_audio_timing_and_headroom(self):
        def mix(cues):
            path = self.project.parent / "test.wav"
            soundtrack(
                {"shots": [{"seconds": 0.5, "cues": cues}]}, 0.5, self.project, path
            )
            with wave.open(str(path), "rb") as wav:
                self.assertEqual(wav.getnchannels(), 2)
                self.assertEqual(wav.getnframes(), 24000)
                return np.frombuffer(wav.readframes(24000), "<i2").astype(float)

        bell, bed = mix([[0.25, "bell", 1]]), mix([])
        self.assertTrue(np.array_equal(bell[:24000], bed[:24000]))
        self.assertGreater(np.max(abs(bell - bed)), 5000)
        self.assertLess(abs(bell).max(), 28000)

    @unittest.skipUnless(shutil.which("ffmpeg"), "FFmpeg needed")
    def test_project_voice_is_mixed_and_padded(self):
        self.project.mkdir()
        tone = np.sin(np.arange(4800) * 2 * np.pi * 440 / 48000)
        with wave.open(str(self.project / "voice.wav"), "wb") as stream:
            stream.setparams((1, 2, 48000, 0, "NONE", ""))
            stream.writeframes((tone * 14000).astype("<i2").tobytes())
        book = {"voice": "voice.wav", "shots": [{"seconds": 1}]}
        out = self.project / "out.wav"
        soundtrack(book, 1, self.project, out)
        with wave.open(str(out), "rb") as stream:
            samples = np.frombuffer(stream.readframes(48000), "<i2")[::2]
        self.assertEqual(len(samples), 48000)
        self.assertGreater(samples[:4800].std(), 5 * samples[4800:].std())

    @unittest.skipUnless(
        shutil.which("ffmpeg") and shutil.which("ffprobe"), "FFmpeg needed"
    )
    def test_export_every_scene(self):
        self.project.mkdir()
        story = json.loads((FORMAT / "demo.json").read_bytes())
        for shot in story["shots"]:
            shot.update(seconds=1 / 12, cues=[], lines=[])
        (self.project / "story.json").write_text(json.dumps(story))
        out = self.project / "short.mp4"
        self.cli("render", self.project, "--width", "180", "--fps", "12", "-o", out)
        streams = json.loads(
            subprocess.check_output(
                [
                    "ffprobe",
                    "-v",
                    "error",
                    "-show_streams",
                    "-of",
                    "json",
                    out,
                ]
            )
        )["streams"]
        self.assertEqual({s["codec_name"] for s in streams}, {"h264", "aac"})
        video = next(s for s in streams if s["codec_type"] == "video")
        self.assertEqual(int(video["nb_frames"]), len(story["shots"]))

    def test_research_is_source_notes_only(self):
        rows = [
            json.loads(s)
            for s in (FORMAT / "research" / "references.jsonl")
            .read_bytes()
            .splitlines()
        ]
        self.assertIn("7721406290940972301", {row["id"] for row in rows})
        for row in rows:
            self.assertTrue(row["url"].endswith(row["id"]))
            self.assertFalse({"comments", "transcripts"} & row.keys())
            self.assertTrue(row["events"])
            for event in row["events"]:
                self.assertTrue(0 <= event["start"] < row["duration"])
