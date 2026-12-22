from contextlib import closing
from pathlib import Path
import tempfile
import json
import unittest

import study
import research


class StudyTests(unittest.TestCase):
    def test_rolling_and_manual(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "x.vtt"
            # The first rolling cue contains a space-only line, not a cue separator.
            path.write_text(
                """WEBVTT

00:00:00.000 --> 00:00:01.000 align:start position:0%
\x20
Hello<00:00:00.500><c> world</c>

00:00:01.000 --> 00:00:02.500 align:start position:0%
Hello world
Test

00:00:03.000 --> 00:00:04.000
A &amp; B
second line
""",
                encoding="utf8",
            )
            self.assertEqual(study.captions(path)[0]["start"], 0)
            self.assertEqual(
                [x["text"] for x in study.captions(path)], ["Hello world", "Test", "A & B second line"]
            )

    def test_repeated_import_and_partial_failure(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp)
            db = path / "local.sqlite"
            data = dict(
                id="demo",
                extractor_key="Youtube",
                webpage_url="https://example.org",
                observed_at="2026-12-20T07:30:00Z",
                comment_count=148,
                view_count=200,
                comments=[dict(text="wow", like_count=10)],
                like_count=4,
            )
            (path / "demo.info.json").write_text(json.dumps(data), "utf8")
            (path / "demo.de.vtt").write_text("WEBVTT\n\n00:00:00.000 --> 00:00:01.000\nGuten Tag", "utf8")
            args = [tmp, "--db", str(db), "--concept", "test"]
            self.assertEqual(study.main(args), 0)
            (path / "bad.info.json").write_text("oops", "utf8")
            self.assertEqual(study.main(args), 1)
            row = json.loads((path / "analysis.json").read_text("utf8"))[0]
            self.assertEqual((row["comment_count"], row["sample"], row["like_rate"]), (148, 1, 2))
            self.assertIsNone(row["cut_candidates"])
            self.assertIn("bad.info.json", (path / "report.md").read_text("utf8"))
            with closing(research.connect(db)) as conn:
                self.assertEqual(len(list(research.find(conn, "test", "Guten Tag", 5))), 1)
                self.assertEqual(
                    conn.execute("SELECT COUNT(*) FROM metrics WHERE video='youtube:demo'").fetchone()[0], 1
                )
