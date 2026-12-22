"""Offline onboarding checks. Use disposable files and a simulated service only."""

import io
import json
import os
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from unittest.mock import patch
from urllib.error import HTTPError, URLError

from tools import eleven, prepare


class OnboardingTests(unittest.TestCase):
    def setUp(self):
        folder = self.enterContext(tempfile.TemporaryDirectory())
        self.root = Path(folder)
        self.env = self.root / ".env"
        self.enterContext(patch.object(eleven, "ROOT", self.root))
        self.enterContext(patch.object(eleven, "ENV", self.env))
        self.enterContext(patch.dict(os.environ, {eleven.NAME: ""}))
        self.editor = self.enterContext(patch.object(eleven, "open_editor"))
        self.http = self.enterContext(patch.object(eleven, "build_opener")).return_value.open

    def cli(self, *argv, code=0):
        stream = io.StringIO()
        with redirect_stdout(stream):
            self.assertEqual(eleven.main(list(argv)), code)
        self.assertNotIn("private-test-value", stream.getvalue())
        return json.loads(stream.getvalue())

    def test_setup_without_voice_is_offline(self):
        self.assertEqual(self.cli("status"), "missing")
        self.assertFalse(self.env.exists())
        self.cli("edit")
        self.assertEqual(self.env.read_text(), "ELEVENLABS_API_KEY=HIER_EINFUEGEN\n")
        self.editor.assert_called_once_with(self.env)
        self.assertEqual(self.cli("check", code=1), {"error": "missing"})
        self.http.assert_not_called()

    def test_repeated_setup_preserves_settings(self):
        self.env.write_bytes(b"KEEP=other\r\n# test")
        self.cli("edit")
        original = self.env.read_bytes()
        self.assertTrue(original.startswith(b"KEEP=other\r\n# test"))
        self.cli("edit")
        self.assertEqual(self.env.read_bytes(), original)
        self.env.write_text('export ELEVENLABS_API_KEY="private-test-value"\n', encoding="utf-8-sig")
        before = self.env.read_bytes()
        self.assertEqual(self.cli("status"), "configured")
        self.cli("edit")
        self.assertEqual(before, self.env.read_bytes())

    def test_check_is_only_a_read(self):
        os.environ[eleven.NAME] = "private-test-value"
        response = self.http.return_value.__enter__.return_value
        response.status = 200
        response.read.return_value = b'{"voices":[{"name":"private-test-value"}]}'
        self.assertEqual(self.cli("check"), "voices_read_ok")
        req = self.http.call_args.args[0]
        self.assertEqual(req.full_url, "https://api.elevenlabs.io/v2/voices?page_size=1")
        self.assertEqual(req.get_method(), "GET")
        self.assertEqual(req.get_header("Xi-api-key"), "private-test-value")
        self.assertFalse(self.env.exists())

    def test_failure_messages_are_private(self):
        self.env.write_text("ELEVENLABS_API_KEY=private-test-value")
        for code, body, reason in [
            (401, b"denied", "key_rejected"),
            (401, b"missing_permissions", "permission_missing"),
            (403, b"", "access_denied"),
            (429, b"", "try_later"),
        ]:
            self.http.side_effect = HTTPError(
                "test", code, "private-test-value", {}, io.BytesIO(body + b"private-test-value")
            )
            self.assertEqual(self.cli("check", code=1), {"error": reason})
        self.http.side_effect = URLError("private-test-value")
        self.assertEqual(self.cli("check", code=1), {"error": "connection_failed"})

    def test_open_only_expected_pages(self):
        with (
            patch.object(eleven.sys, "platform", "linux"),
            patch.object(eleven.webbrowser, "open_new_tab", return_value=False) as browser,
        ):
            for name, url in eleven.PAGES.items():
                self.assertEqual(self.cli("open", name), {"open_manually": url})
                browser.assert_called_with(url)
        self.http.assert_not_called()

    def test_notepad_uses_only_file_path(self):
        with (
            patch.object(eleven.sys, "platform", "win32"),
            patch.dict(os.environ, {"SystemRoot": "Windows"}),
            patch.object(eleven.subprocess, "Popen") as spawn,
        ):
            self.real_editor(self.env)
            exe, path = spawn.call_args.args[0]
            self.assertEqual(Path(exe).name, "notepad.exe")
            self.assertEqual(path, str(self.env))

    real_editor = staticmethod(eleven.open_editor)

    def test_production_uses_project_configuration(self):
        self.env.write_text("ELEVENLABS_API_KEY=private-test-value")
        script = self.root / "projects/folge/script.txt"
        script.parent.mkdir(parents=True)
        script.write_text("Test")
        output = self.root / "projects/folge/voice.mp3"
        response = self.http.return_value.__enter__.return_value
        response.status = 200
        response.read.return_value = b"simulated-audio"
        response.headers.get_content_type.return_value = "audio/mpeg"
        args = ["speak", str(script), str(output), "--voice", "abc", "--spend-credits"]
        self.assertEqual(self.cli(*args), "audio_saved")
        self.assertEqual(self.http.call_args.args[0].get_method(), "POST")
        self.assertEqual(self.cli(*args, code=1), {"error": "output_exists"})
        self.http.assert_called_once()

    def test_setup_versions_preview(self):
        preview = prepare.next_sheet(self.root)
        preview.write_bytes(b"existing")
        self.assertEqual(prepare.next_sheet(self.root).name, "setup-2.jpg")
        self.assertEqual(preview.read_bytes(), b"existing")

    def test_bad_env_can_be_repaired_without_automated_rewrites(self):
        broken = b"ELEVENLABS_API_KEY=private-test-value\nELEVENLABS_API_KEY=\n"
        self.env.write_bytes(broken)
        self.assertEqual(self.cli("status", code=1), {"error": "duplicate_entry"})
        self.cli("edit")
        self.editor.assert_called_once_with(self.env)
        self.assertEqual(self.env.read_bytes(), broken)
        self.http.assert_not_called()

    def test_no_graphics_still_prepares_local_database_only(self):
        with (
            patch.object(prepare, "ROOT", self.root),
            patch.object(prepare, "inspect", return_value={"cpp": True, "opengl43": None}),
            patch.object(prepare.subprocess, "run") as call,
            patch("sys.argv", ["prepare.py"]),
            redirect_stdout(io.StringIO()),
        ):
            self.assertEqual(prepare.main(), 2)
            call.assert_called_once_with(
                ["uv", "run", "--locked", "research.py", "init"], cwd=self.root, check=True
            )
            self.assertEqual(list((self.root / "projects").iterdir()), [])
            self.assertTrue((self.root / "output").is_dir())
