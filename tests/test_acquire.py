import contextlib
from importlib.util import find_spec
import io
import json
from pathlib import Path
import runpy
import tempfile
import unittest
from unittest.mock import patch


acquire = runpy.run_path(str(Path(__file__).resolve().parents[1] / "research/acquire.py"))
YT = "https://youtu.be/aaaaaaaaaaa"
TT = "https://www.tiktok.com/@demo/video/1234567890123456789"


class AcquisitionTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.path = Path(temp.name)
        self.calls = []

    @contextlib.contextmanager
    def fake(self, opts):
        self.opts = opts
        yield self

    def extract_info(self, url, download):
        self.calls.append(url)
        if not download:
            return {"entries": [{"id": letter * 11} for letter in "abc"]}
        _, video_id, _ = acquire["canonical"](url)
        if video_id == "bbbbbbbbbbb":
            raise RuntimeError("unavailable https://example.invalid/?private=1")
        if video_id == "ccccccccccc":
            return dict(id=video_id, duration=31, availability="private")
        folder = Path(self.opts["paths"]["home"])
        if not self.opts["skip_download"]:
            folder.mkdir(parents=True, exist_ok=True)
            (folder / f"{video_id}.mp4").write_bytes(b"fixture")
        return dict(
            id=video_id,
            title="Example",
            duration=40,
            comment_count=8,
            comments=[dict(text=f"example {i}", author="private", like_count=i) for i in range(3)],
        )

    def cli(self, *args, factory="fake"):
        with contextlib.redirect_stdout(io.StringIO()):
            return acquire["main"](
                [str(self.path), "--pause", "0", *args], self.fake if factory == "fake" else factory
            )

    def events(self):
        return [json.loads(line) for line in (self.path / "acquisition.jsonl").read_text("utf8").splitlines()]

    def test_limit_privacy_resume_and_video_upgrade(self):
        urls = self.path / "urls.txt"
        urls.write_text(f"# list\n{YT}?tracking=1\nhttps://youtube.com/shorts/aaaaaaaaaaa\n{TT}\n", "utf8")
        args = ("--urls", str(urls), "--comments", "2", "--limit", "2", "--search", "unused")
        self.assertEqual(self.cli(*args), 0)
        self.assertEqual(len(self.calls), 2)
        self.assertNotIn("tracking", self.calls[0])
        meta = self.path / "youtube/aaaaaaaaaaa/aaaaaaaaaaa.info.json"
        info = json.loads(meta.read_text("utf8"))
        self.assertNotIn("author", info["comments"][0])
        self.assertEqual(len(info["comments"]), 2)
        self.assertEqual(self.events()[-1]["gaps"], ["comments"])
        self.assertEqual(self.cli(*args), 0)
        self.assertEqual(len(self.calls), 2)
        self.assertEqual(self.events()[-2]["observed_at"], info["observed_at"])
        self.assertEqual(self.cli(*args, "--video"), 0)
        self.assertEqual(len(list(self.path.rglob("*.mp4"))), 2)
        self.assertEqual(self.cli(*args, "--video"), 0)
        self.assertEqual(len(self.calls), 4)
        self.assertEqual(self.cli(*args, "--refresh"), 0)
        self.assertEqual(len(self.calls), 6)

    def test_search_deduplication_failure_and_retry(self):
        args = ("--url", YT, "--search", "demo", "--limit", "3")
        self.assertEqual(self.cli(*args), 1)
        self.assertEqual([x["status"] for x in self.events()], ["ok", "error", "filtered"])
        self.assertNotIn("private=1", self.events()[1]["error"])
        self.assertEqual(self.cli(*args), 1)
        self.assertEqual(self.calls.count("ytsearch3:demo"), 1)
        self.assertEqual(len(self.calls), 6)
        self.assertEqual(len(list(self.path.rglob("*.info.json"))), 1)

    def test_duration_and_invalid_host(self):
        self.assertEqual(
            self.cli("--url", "https://youtu.be.example.org/aaaaaaaaaaa", "--url", YT, "--max-seconds", "30"),
            1,
        )
        self.assertEqual(len(self.calls), 1)
        self.assertEqual([x["status"] for x in self.events()], ["error", "filtered"])

    @unittest.skipUnless(find_spec("yt_dlp"), "install the research extra to test yt-dlp")
    def test_real_downloader_offline_with_inline_subtitles(self):
        from yt_dlp import YoutubeDL
        from yt_dlp.extractor.youtube import YoutubeIE

        data = dict(
            id="aaaaaaaaaaa",
            title="Fake offline",
            duration=31,
            url="https://example.invalid/a.mp4",
            view_count=33,
            availability="public",
            comment_count=148,
            __post_extractor=lambda: dict(comments=[{"text": "test", "author": "private"}], comment_count=1),
            subtitles={"en": [{"ext": "vtt", "data": "WEBVTT\n\n00:00:00.000 --> 00:00:01.100\nTest\n"}]},
        )
        with (
            patch.object(YoutubeIE, "_real_extract", return_value=data),
            patch.object(YoutubeDL, "urlopen", side_effect=AssertionError("No network")),
        ):
            self.assertEqual(self.cli("--url", YT, "--subs", "en,de", "--comments", "5", factory=None), 0)
        self.assertTrue((self.path / "youtube/aaaaaaaaaaa/aaaaaaaaaaa.en.vtt").is_file())
        meta = json.loads((self.path / "youtube/aaaaaaaaaaa/aaaaaaaaaaa.info.json").read_text("utf8"))
        self.assertEqual((meta["comment_count"], meta["sample_size"]), (148, 1))
        self.assertEqual(self.events()[0]["gaps"], ["subtitles:de"])
