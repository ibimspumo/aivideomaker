import json
import shutil
import tempfile
import unittest
import wave
from pathlib import Path
from unittest.mock import patch

import numpy as np

import sound


@unittest.skipUnless(shutil.which("ffmpeg"), "FFmpeg needed for audio integration tests")
class SoundTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.folder = Path(tmp.name)

    def track(self, name, data):
        with wave.open(str(self.folder / name), "wb") as file:
            file.setparams((2, 2, sound.RATE, 0, "NONE", "not compressed"))
            file.writeframes(np.asarray(data, "<i2").tobytes())

    def plan(self, **spec):
        data = {"shots": [["one", 4, 24], ["two", 90, 100]], "sound": spec}
        (self.folder / "edit.json").write_text(json.dumps(data), "utf-8")

    def result(self, **args):
        with wave.open(str(sound.mix(self.folder, **args))) as file:
            self.assertEqual(file.getframerate(), 48000)
            self.assertEqual(file.getnchannels(), 2)
            self.assertEqual(file.getnframes(), 48000)
            return np.frombuffer(file.readframes(48000), "<i2").reshape(-1, 2)

    def test_alignment_gain_tail_and_repeated_cues(self):
        self.track("tap.wav", [[10000, 0]] * 1600)
        self.plan(effects=[[29.5, "tap.wav", 0], [1, "tap.wav", -6]])
        with patch.object(sound, "decode", wraps=sound.decode) as decoder:
            out = self.result()
            self.assertEqual(decoder.call_count, 1)
        self.assertEqual(np.count_nonzero(out[:, 0]), 2400)
        self.assertEqual(out[1600, 0], 5012)
        self.assertEqual(out[-800, 0], 10000)
        self.assertFalse(out[:, 1].any())
        with self.assertRaises(FileExistsError):
            sound.mix(self.folder)

    def test_trim_leading_silence(self):
        self.track("tap.wav", [[0, 0]] * 480 + [[2300, 0]] * 480)
        self.plan(effects=[[1.5, "tap.wav", 0, 10]])
        out = self.result()
        self.assertEqual(out[2399, 0], 0)
        self.assertEqual(out[2400, 0], 2300)
        self.assertEqual(np.count_nonzero(out[:, 0]), 480)

    def test_ducking_and_peak(self):
        self.track("voice.wav", [[0, 0]] * 9600 + [[6000, 0]] * 19200)
        self.track("bed.wav", [[0, 10000]] * 48000)
        for enabled in (False, True):
            self.plan(voice="voice.wav", music="bed.wav", music_db=0, ducking=enabled)
            out = self.result(output=f"bed-{enabled}.wav")
            self.assertEqual(out[20000, 0], 6000)
            self.assertEqual(out[20000, 1], 2800 if enabled else 10000)
            self.assertEqual(out[100, 1], 10000)
        self.plan(effects=[[0, "bed.wav", 12], [0, "bed.wav", 12]])
        out = self.result()
        self.assertAlmostEqual(out.max() / 32767, 10 ** (-1.5 / 20), places=4)

    def test_no_fetch_by_default_and_reuse(self):
        self.track("tap.wav", [[1234, 0]] * 4800)
        clip = sound.ffmpeg("-i", self.folder / "tap.wav", "-f", "mp3", "-")
        self.plan(effects=[[0, "tap", 0], [10, "tap", -5]])
        page = "https://www.myinstants.com/en/instant/tap/"
        html = b'<meta property="og:audio" content="/media/sounds/click.mp3">'
        with (
            patch.object(sound, "CACHE", self.folder / "sounds"),
            patch.object(sound, "catalog", return_value={"tap": page}),
            patch.object(sound, "download", side_effect=[html, clip]) as download,
        ):
            with self.assertRaises(FileNotFoundError):
                sound.mix(self.folder)
            download.assert_not_called()
            a = self.result(fetch=True)
            b = self.result(output="cached.wav")
            np.testing.assert_array_equal(a, b)
            self.assertEqual(download.call_count, 2)
            self.assertEqual(download.call_args.args[0], "https://www.myinstants.com/media/sounds/click.mp3")

    def test_missing_and_invalid_cues(self):
        for tick, path, db in (
            (30, "tap.wav", 0),
            (-1, "tap.wav", 0),
            (0, "../tap.wav", 0),
            (1, "tap.wav", 99),
        ):
            self.plan(effects=[[tick, path, db]])
            with self.assertRaises(ValueError):
                sound.mix(self.folder)
        self.plan(effects=[[2, "tap.wav", -5]])
        with self.assertRaises(FileNotFoundError):
            sound.mix(self.folder)
        self.assertFalse((self.folder / "mix.wav").exists())

    def test_remix_copies_video(self):
        first = self.folder / "first.mp4"
        second = self.folder / "second.mp4"
        sound.ffmpeg("-f", "lavfi", "-i", "testsrc2=s=64x64:r=30:d=1", "-c:v", "libx264", first)
        self.track("tap.wav", [[10000, 0]] * 1600)
        self.plan(effects=[[0, "tap.wav", 0]])
        sound.remix(first, sound.mix(self.folder), second)

        def encoded(path):
            return sound.ffmpeg("-i", path, "-map", "0:v:0", "-c:v", "copy", "-f", "h264", "-")

        self.assertEqual(encoded(first), encoded(second))
        self.assertGreater(sound.decode(second, 48000).max(), 0.05)
        with self.assertRaises(FileExistsError):
            sound.remix(first, self.folder / "mix.wav", second)
