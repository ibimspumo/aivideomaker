"""Offline casting, timed dialogue and voice measurements."""

from contextlib import closing, redirect_stdout
from pathlib import Path
import tempfile
import io
import json
import wave
import unittest
from unittest.mock import patch

import numpy as np

import research
from tools import voice_study, eleven, dialogue


class VoiceTests(unittest.TestCase):
    def setUp(self):
        self.root = Path(self.enterContext(tempfile.TemporaryDirectory()))
        self.folder = self.root / "projects/test"
        self.folder.mkdir(parents=True)

    def test_seed_and_measurement(self):
        data = voice_study.summarize(2, [(0.05, 0.5), (1, 1.5)], [[0.2, 0.3, "one"], [1, 1.2, "two"]])
        self.assertEqual(data["median_pause"], 0.5)
        self.assertEqual(data["wps"], 1)
        with closing(research.connect(self.root / "research.sqlite")) as db:
            research.seed(db)
            research.seed(db)
            for folder in (research.ROOT / "formats").glob("*/format.json"):
                slug = folder.parent.name
                rows = db.execute(
                    "SELECT * FROM concepts JOIN voice_profiles USING(video) WHERE concept=?", (slug,)
                ).fetchall()
                self.assertTrue(rows, slug)
                self.assertTrue(any(r["direction"] for r in rows), slug)
                self.assertFalse(
                    any(r["wps"] is not None for r in rows)
                    if slug == "marble-music"
                    else any(r["wps"] is None for r in rows)
                )

    def test_preset_uses_list_and_explicit_voice_override(self):
        source = self.folder / "line.txt"
        source.write_text("Test")
        with (
            patch.object(eleven, "ROOT", self.root),
            patch.object(eleven, "request") as http,
            redirect_stdout(io.StringIO()),
        ):
            http.side_effect = [b'{"voices":[{"name":"George - Test","voice_id":"g1"}]}', b"x", b"y"]
            args = [
                "speak",
                str(source),
                str(self.folder / "take.mp3"),
                "--profile",
                "archive",
                "--language",
                "de",
                "--spend-credits",
            ]
            self.assertEqual(eleven.main(args), 0)
            route, payload = http.call_args.args
            self.assertEqual(route, "v1/text-to-speech/g1")
            self.assertEqual(payload["voice_settings"]["speed"], 0.93)
            self.assertEqual(payload["language_code"], "de")
            args[2] = str(self.folder / "take2.mp3")
            self.assertEqual(eleven.main([*args, "--voice", "custom"]), 0)
            self.assertEqual(http.call_args.args[0], "v1/text-to-speech/custom")
            self.assertEqual(http.call_count, 3)

    def test_dialogue_alignment_and_overrun(self):
        plan = self.folder / "dialogue.json"
        plan.write_text(json.dumps({"seconds": 1, "takes": [{"file": "v.wav", "start": 0.5, "end": 0.75}]}))
        with patch.object(dialogue, "decode", return_value=np.ones((2400, 2), "f4")):
            with wave.open(str(dialogue.assemble(self.folder))) as file:
                x = np.frombuffer(file.readframes(48000), "<i2").reshape(-1, 2)
                self.assertEqual(len(x), 48000)
                self.assertFalse(x[:24000].any())
                self.assertTrue(x[24000:26400].all())
                self.assertFalse(x[26400:].any())
        with (
            patch.object(dialogue, "decode", return_value=np.ones((12001, 2), "f4")),
            self.assertRaises(ValueError),
        ):
            dialogue.assemble(self.folder, "v2.wav")
        self.assertFalse((self.folder / "v2.wav").exists())
