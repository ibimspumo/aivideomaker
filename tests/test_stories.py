"""Exercise the two shot libraries in isolated interpreters with no graphics driver."""

import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
FORMATS = {"roblox-rules": 270, "roblox-progression": 240}


class StoryTests(unittest.TestCase):
    def test_project_and_shot_catalog(self):
        for slug in FORMATS:
            with self.subTest(slug=slug), tempfile.TemporaryDirectory() as tmp:
                project = Path(tmp) / "scene"
                cli = [sys.executable, ROOT / "video.py", slug]
                subprocess.run([*cli, "new", project], check=True, capture_output=True)
                for name in ("edit.json", "scenes.py"):
                    self.assertEqual(
                        (project / name).read_bytes(), (ROOT / "formats" / slug / name).read_bytes()
                    )
                catalog = json.loads(subprocess.check_output([*cli, "catalog"]))
                for shot, *_ in json.loads((project / "edit.json").read_bytes())["shots"]:
                    self.assertIn(shot, catalog["shots"])

    def test_evaluate_all_scenes_out_of_order(self):
        # The town engine's legacy modules have generic names. Keep them out of the test interpreter.
        subprocess.run(
            [
                sys.executable,
                "-c",
                """
from pathlib import Path
import json,runpy,sys
import numpy as np
from town import Timeline
for slug,duration in json.loads(sys.argv[1]).items():
    path=Path("formats")/slug
    shots=runpy.run_path(str(path/"scenes.py"))["SCENES"]
    plan=Timeline(path/"edit.json",shots)
    assert plan.length==duration
    for shot in plan.shots:
        first=shot.scene(shot.start).finish().parts
        end=shot.scene(shot.end-0.5).finish().parts
        second=shot.scene(shot.start).finish().parts
        assert first and end and first.keys()==second.keys()
        for key in first:
            assert np.isfinite(first[key]).all()
            np.testing.assert_array_equal(first[key],second[key])
""",
                json.dumps(FORMATS),
            ],
            check=True,
            cwd=ROOT,
        )
