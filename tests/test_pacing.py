"""Verify timing for all formats without running project code or a renderer."""

import io
import json
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
from unittest.mock import patch

from tools import pacing

FORMATS = Path(__file__).resolve().parents[1] / "formats"


class PacingTests(unittest.TestCase):
    def cli(self, *args):
        stream = io.StringIO()
        with redirect_stdout(stream):
            pacing.main(list(map(str, args)))
        return json.loads(stream.getvalue())

    def test_examples(self):
        for path, seconds, count in [
            ("roblox-in-this-town/demo.json", 7.9333, 6),
            ("roblox-progression/edit.json", 8, 4),
            ("roblox-rules/edit.json", 9, 5),
            ("cinematic-shorts/demo/edit.json", 6.4, 5),
            ("character-drama/demo.json", 8, 5),
            ("dread-archives/demo.json", 39, 12),
            ("marble-music/demo.json", 12, 3),
        ]:
            with self.subTest(path=path):
                result = self.cli(FORMATS / path)
                self.assertEqual(result["seconds"], seconds)
                self.assertEqual(result["sections"], count)
                self.assertEqual(result["cuts"][-1]["out"], seconds)
                self.assertTrue(result["captions"] or result["notes"])

    def test_ticks_and_preexisting_audio(self):
        edit = {"shots": [["opening", 12, 42]], "sound": {"effects": [[15, "pop", -4]]}}
        self.assertEqual(pacing.report(edit)["sounds"], [[0.5, "pop"]])
        self.assertFalse(pacing.report({**edit, "audio": "mix.wav"})["sounds"])

    def test_local_dialogue_replaces_caption_and_can_clear(self):
        shots = [
            {"until": 1, "caption": "Discard", "lines": [[0, "First"]]},
            {"until": 3, "caption": "Next", "lines": [[0.5, "*Stop!"], [0.7, ""], [1, "End"]]},
        ]
        result = pacing.report({"shots": shots})
        self.assertEqual(
            [(c["in"], c["out"], c["text"]) for c in result["captions"]],
            [(0, 1, "First"), (1, 1.5, "Next"), (1.5, 1.7, "Stop!"), (2, 3, "End")],
        )
        self.assertEqual([r["at"] for r in result["review"]], [1.5])

    def test_local_cues_and_notes(self):
        story = self.cli(FORMATS / "dread-archives/demo.json")
        self.assertIn([2.5, "wake"], story["sounds"])
        self.assertEqual(story["captions"][1]["in"], 2.5)
        song = self.cli(FORMATS / "marble-music/demo.json")
        self.assertEqual(song["notes"][11], [4.25, 74])
        self.assertEqual(song["review"], [])

    def test_reject_out_of_shot_or_reversed_events(self):
        for shot in [
            {"until": 2, "lines": [[-0.1, "X"]]},
            {"until": 2, "lines": [[0.5, ""], [0.4, "X"]]},
            {"until": 2, "lines": [[1, ""]]},
        ]:
            with self.subTest(shot=shot), self.assertRaises(ValueError):
                pacing.report({"shots": [{"until": 1}, shot]})
        scenes = [{"scene": "a", "seconds": 1}, {"scene": "b", "seconds": 1, "cues": [[-0.2, "bell"]]}]
        with self.assertRaises(ValueError):
            pacing.report({"shots": scenes})

    @patch("tools.pacing.subprocess.check_output")
    def test_export_check(self, probe):
        video = {
            "codec_type": "video",
            "codec_name": "h264",
            "avg_frame_rate": "30/1",
            "width": 540,
            "height": 960,
            "duration": "8",
        }
        audio = {"codec_type": "audio", "codec_name": "aac", "duration": "8.02"}
        folder = FORMATS / "roblox-progression"
        probe.return_value = json.dumps({"streams": [video, audio]})
        check = self.cli(folder, "--check", "movie.mp4")["export"]
        self.assertEqual(check["audio"], "aac")
        self.assertEqual(check["issues"], [])
        probe.return_value = json.dumps(
            {"streams": [{**video, "width": 960, "duration": "7"}, {**audio, "duration": "7"}]}
        )
        self.assertEqual(len(self.cli(folder, "--check", "movie.mp4")["export"]["issues"]), 3)
        probe.return_value = json.dumps({"streams": [video]})
        self.assertIsNone(self.cli(folder, "--check", "silent.mp4")["export"]["audio"])
        probe.return_value = json.dumps({"streams": [audio]})
        with self.assertRaisesRegex(ValueError, "No video"):
            pacing.inspect_video(Path("audio.mp4"), 8)

    def test_cli_errors(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            for name in ("edit.json", "story.json"):
                (folder / name).write_text('{"shots":[]}')
                stream = io.StringIO()
                with redirect_stderr(stream), self.assertRaises(SystemExit) as exc:
                    self.cli(folder)
                self.assertEqual(exc.exception.code, 2)
                self.assertNotIn("Traceback", stream.getvalue())
                self.assertIn("nonempty" if name == "edit.json" else "Choose one", stream.getvalue())
