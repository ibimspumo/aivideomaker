"""Check the shared audio and animation clock without graphics or external recordings."""

import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import numpy as np

FORMAT = Path(__file__).resolve().parents[1] / "formats/marble-music"
DEMO = FORMAT / "demo.json"
with patch.object(sys, "path", [str(FORMAT), *sys.path]):
    import score


class ScoreTests(unittest.TestCase):
    def test_demo_spacing_and_musical_contrast(self):
        song = score.load(DEMO)
        self.assertEqual(song.duration, 12)
        self.assertEqual(len({s.instrument for s in song.sections}), 3)
        self.assertEqual([s.start for s in song.sections], [0, 4, 8])
        for section in song.sections:
            times = np.array([hit.time - section.start for hit in section.hits])
            self.assertTrue(10 <= len(times) <= 13)
            self.assertTrue(0.25 <= times[0] <= 0.4)
            self.assertTrue(np.all((0.22 <= np.diff(times)) & (np.diff(times) <= 0.5)))
            self.assertGreaterEqual(section.duration - times[-1], 0.65)

    def test_repeatable_mix_and_pitched_contacts(self):
        song = score.load(DEMO)
        audio = score.synthesize(song)
        self.assertEqual(audio.shape, (12 * 48000, 2))
        self.assertEqual(audio.dtype, np.float32)
        self.assertTrue(np.isfinite(audio).all())
        self.assertTrue(0.7 < np.max(np.abs(audio)) < 0.85)
        self.assertGreater(np.std(audio[:, 0] - audio[:, 1]), 0.02)
        np.testing.assert_array_equal(audio, score.synthesize(song))
        for section in song.sections:
            hit = section.hits[0]
            i = round(hit.time * score.RATE)
            onset = audio[i : i + 7200].mean(axis=1)
            spectrum = np.abs(np.fft.rfft(onset * np.hanning(len(onset)), n=score.RATE))
            frequency = 440 * 2 ** ((hit.midi - 69) / 12)
            self.assertAlmostEqual(np.argmax(spectrum), frequency, delta=5)

    def test_editing_tempo_meter_and_notes(self):
        data = json.loads(DEMO.read_text())
        data.update(bpm=90, beats_per_bar=3)
        for row in data["sections"]:
            row["hits"] = [[0.5, 65], [2, 67]]
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "notes.json"
            path.write_text(json.dumps(data))
            song = score.load(path)
            self.assertEqual(song.duration, 12)
            self.assertAlmostEqual(song.sections[1].hits[0].time, 4 + 1 / 3)
            self.assertEqual(song.sections[2].hits[1].midi, 67)

    def test_bad_score(self):
        bad = [
            {"hits": [[1, 60], [1, 62]]},
            {"hits": [[8, 63]]},
            {"hits": [[1, 128]]},
            {"chords": [[43, 62]]},
            {"instrument": "unknown"},
        ]
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "bad.json"
            for change in bad:
                data = json.loads(DEMO.read_text())
                data["sections"][0].update(change)
                path.write_text(json.dumps(data))
                with self.subTest(change=change), self.assertRaises(ValueError):
                    score.load(path)
