"""Verify format discovery and dispatch without a GPU or a project."""

import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

import video


class FormatTests(unittest.TestCase):
    def setUp(self):
        self.root = Path(self.enterContext(tempfile.TemporaryDirectory()))
        shutil.copy(video.ROOT / "video.py", self.root)
        self.cli = self.root / "formats/demo/cli.py"
        self.cli.parent.mkdir(parents=True)
        self.manifest = self.cli.with_name("format.json")
        self.manifest.write_text('{"name":"Demo", "entry":"formats/demo/cli.py"}')
        self.cli.write_text("raise RuntimeError('Must not execute during list')")

    def run_cli(self, *args, code=0):
        result = subprocess.run(
            [sys.executable, self.root / "video.py", *args], text=True, capture_output=True, check=False
        )
        self.assertEqual(result.returncode, code, result.stderr)
        return result.stdout

    def test_town_points_to_existing_cli_and_skill(self):
        info = video.describe(video.ROOT / "formats/roblox-in-this-town/format.json")
        self.assertEqual(info["entry"], "town.py")
        self.assertEqual(info["skill"], "skills/roblox-in-this-town/SKILL.md")

    def test_listing_uses_only_manifests(self):
        (self.root / "formats/other").mkdir()
        (self.root / "projects").mkdir()
        (self.root / "projects/format.json").write_text("invalid")
        self.assertEqual(
            json.loads(self.run_cli("list")),
            [{"id": "demo", "name": "Demo", "entry": "formats/demo/cli.py", "skill": None}],
        )

    def test_independent_format_preserves_arguments_imports_and_exit_code(self):
        (self.root / "common_part.py").write_text("value = 42")
        self.cli.with_name("local_part.py").write_text("value = 7")
        self.cli.write_text(
            "import json, sys, common_part, local_part\n"
            "print(json.dumps([common_part.value, local_part.value, *sys.argv[1:]]))\n"
            "sys.exit(3)\n"
        )
        args = ["--help", "--", "projects/one two", "--look", "high"]
        self.assertEqual(json.loads(self.run_cli("demo", *args, code=3)), [42, 7, *args])

    def test_reject_unknown_format_and_project_scripts(self):
        self.run_cli("../projects", code=2)
        (self.root / "projects").mkdir()
        (self.root / "projects/cli.py").write_text("raise RuntimeError('Unexpected execution')")
        self.manifest.write_text('{"name":"Demo", "entry":"projects/cli.py"}')
        self.run_cli("demo", code=2)
