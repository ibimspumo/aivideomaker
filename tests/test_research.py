from contextlib import closing
from pathlib import Path
import tempfile
import json
import unittest

import research


class ResearchTest(unittest.TestCase):
    def test_sound_catalog_is_separate_and_searchable(self):
        with tempfile.TemporaryDirectory() as tmp, closing(research.connect(Path(tmp) / "data.db")) as db:
            rows = list(research.sounds(db))
            self.assertGreaterEqual(len(rows), 100)
            self.assertTrue(all("/instant/" in row["url"] and row["cue"] for row in rows))
            self.assertIn("huh", [r["id"] for r in research.sounds(db, "Kevin")])
            self.assertEqual(next(research.sounds(db, "vine-boom"))["id"], "vine-boom")
            self.assertEqual(db.execute("SELECT count(*) FROM videos").fetchone()[0], 0)

    def test_original_links(self):
        with tempfile.TemporaryDirectory() as tmp, closing(research.connect(Path(tmp) / "data.db")) as db:
            research.seed(db)
            for concept in (research.DEFAULT, "rendering"):
                links = research.original_urls(db, concept)
                videos = db.execute("SELECT count(*) FROM concepts WHERE concept=?", (concept,)).fetchone()[0]
                self.assertEqual(len(links), videos)
                self.assertTrue(all(u.startswith("https://") for u in links))
            rows = list(research.find(db, "rendering", "lighting", 5))
            self.assertEqual(rows[0]["url"], "https://www.youtube.com/watch?v=tLwUxViXynU")
            for url in (None, "", "local.mp4", "https://", "https://x.org/a\nb"):
                with self.assertRaises(ValueError):
                    research.save(db, "bad", dict(platform="demo", id="1", source="test", url=url))

    def test_seed_and_search(self):
        with tempfile.TemporaryDirectory() as tmp, closing(research.connect(Path(tmp) / "data.db")) as db:
            research.seed(db)
            before = db.total_changes
            self.assertGreater(before, 0)
            research.seed(db)
            rows = research.find(db, research.DEFAULT, "Goldfisch", 20)
            self.assertEqual([r["start"] for r in rows if r["kind"] in ("setup", "payoff")], [10.03, 68.97])
            self.assertEqual(db.execute("SELECT COUNT(*) FROM transcripts").fetchone()[0], 0)
            self.assertEqual(db.execute("SELECT COUNT(*) FROM comments").fetchone()[0], 0)

    def test_batch_and_history(self):
        with tempfile.TemporaryDirectory() as tmp, closing(research.connect(Path(tmp) / "data.db")) as db:
            path = Path(tmp) / "test.info.json"
            for day in [2, 1, 2]:
                path.write_text(
                    json.dumps(
                        dict(
                            id="test",
                            extractor_key="Youtube",
                            webpage_url="https://example.org",
                            view_count=day * 100,
                            comments=[dict(text="A", like_count=1), dict(text="B", like_count=2)],
                        )
                    ),
                    encoding="utf8",
                )
                item = research.metadata(path, f"2026-01-0{day}T08:00:00Z", 1)
                research.save(db, "demo", item)
            self.assertEqual(db.execute("SELECT views FROM latest").fetchone()[0], 200)
            self.assertEqual(db.execute("SELECT count(*) FROM metrics").fetchone()[0], 2)
            self.assertEqual([r["text"] for r in research.find(db, "demo", "comment", 5)], ["B", "B"])
            self.assertEqual(list(research.find(db, "other", "comment", 5)), [])
