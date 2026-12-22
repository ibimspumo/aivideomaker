"""Local ElevenLabs connection. No account data or API keys in setup output."""

import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import webbrowser
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.request import HTTPRedirectHandler, Request, build_opener

ROOT = Path(__file__).resolve().parents[1]
ENV = ROOT / ".env"
NAME = "ELEVENLABS_API_KEY"
PROFILES = Path(__file__).with_name("voice_profiles.json")
PLACEHOLDER = "HIER_EINFUEGEN"
PAGES = {
    "signup": "https://elevenlabs.io/app/sign-up",
    "pricing": "https://elevenlabs.io/pricing/api",
    "keys": "https://elevenlabs.io/app/developers/api-keys",
}
LINE = re.compile(r"^\s*(?:export\s+)?ELEVENLABS_API_KEY\s*=(.*)$")


class SetupError(Exception):
    """Only show fixed messages, never a request, response or file content."""


def local_entry(*, editing=False):
    if ENV.is_symlink() or (ENV.exists() and not ENV.is_file()):
        raise SetupError("unsafe_env_path")
    if not ENV.exists():
        return None
    try:
        lines = ENV.read_text(encoding="utf-8-sig").splitlines()
    except UnicodeError:
        if editing:
            return ""
        raise SetupError("save_as_utf8") from None
    matches = [m[1].strip() for line in lines if (m := LINE.match(line))]
    if len(matches) > 1:
        if editing:
            return ""
        raise SetupError("duplicate_entry")
    if not matches:
        return None
    value = matches[0].split(" #", 1)[0].strip()
    if len(value) >= 2 and value[0] in ("'", '"') and value[-1] == value[0]:
        value = value[1:-1].strip()
    return value


def credential():
    value = local_entry()
    if not value or value == PLACEHOLDER:
        value = os.environ.get(NAME, "").strip()
    if value == PLACEHOLDER:
        return ""
    if value and (not value.isascii() or not value.isprintable() or any(c.isspace() for c in value)):
        raise SetupError("check_paste")
    return value


def open_editor(path):
    if sys.platform == "win32":
        cmd = [str(Path(os.environ["SystemRoot"]) / "System32" / "notepad.exe"), str(path)]
    elif sys.platform == "darwin":
        cmd = ["open", "-a", "TextEdit", str(path)]
    else:
        editor = next(
            (
                x
                for x in ("gnome-text-editor", "gedit", "kate", "xed", "mousepad", "kwrite")
                if shutil.which(x)
            ),
            None,
        )
        if not editor:
            raise SetupError("editor_unavailable")
        cmd = [editor, str(path)]
    subprocess.Popen(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)


def edit():
    # Keep unrelated settings byte-for-byte, including comments and quoting.
    if local_entry(editing=True) is None:
        prefix = "\n" if ENV.exists() and ENV.stat().st_size else ""
        flags = os.O_WRONLY | os.O_APPEND | os.O_CREAT | getattr(os, "O_NOFOLLOW", 0)
        with os.fdopen(os.open(ENV, flags, 0o600), "a", encoding="utf-8") as file:
            file.write(f"{prefix}{NAME}={PLACEHOLDER}\n")
    open_editor(ENV)
    return "editor_requested"


class DirectOnly(HTTPRedirectHandler):
    def redirect_request(self, *args, **kwargs):
        raise SetupError("unexpected_redirect")


def request(route, payload=None):
    key = credential()
    if not key:
        raise SetupError("missing")
    data = None if payload is None else json.dumps(payload).encode()
    req = Request(
        "https://api.elevenlabs.io/" + route,
        data=data,
        headers={"xi-api-key": key, "Content-Type": "application/json"},
    )
    try:
        with build_opener(DirectOnly()).open(req, timeout=15 if data is None else 120) as response:
            if response.status != 200:
                raise SetupError("unexpected_response")
            if data is not None and not response.headers.get_content_type().startswith("audio/"):
                raise SetupError("unexpected_response")
            return response.read()
    except HTTPError as exc:
        with exc:
            body = exc.read(16384)
        if exc.code in (401, 403) and b"missing_permissions" in body:
            raise SetupError("permission_missing") from None
        status = {401: "key_rejected", 403: "access_denied", 429: "try_later"}.get(exc.code, "api_error")
        raise SetupError(status) from None
    except (URLError, OSError):
        raise SetupError("connection_failed") from None


def voices(check):
    response = request("v2/voices?page_size=" + ("1" if check else "100"))
    try:
        rows = json.loads(response)["voices"]
        if not isinstance(rows, list):
            raise TypeError
        if check:
            return "voices_read_ok"
        return [{"name": v["name"], "id": v["voice_id"]} for v in rows]
    except (ValueError, TypeError, KeyError):
        raise SetupError("unexpected_response") from None


def generate(args):
    source = args.input.resolve()
    projects = (ROOT / "projects").resolve()
    if (
        not source.is_relative_to(projects)
        or source.suffix.lower() != ".txt"
        or source.name.startswith(".env")
    ):
        raise SetupError("choose_text_in_projects")
    out = args.output.resolve()
    if not out.is_relative_to(projects) or out.suffix.lower() != ".mp3":
        raise SetupError("choose_mp3_in_projects")
    if out.exists():
        raise SetupError("output_exists")
    text = source.read_text(encoding="utf-8-sig").strip()
    if not text:
        raise SetupError("empty_script")
    if args.action == "speak":
        preset = profiles().get(args.profile, {})
        if not args.voice and preset:
            matches = [v["id"] for v in voices(False) if v["name"].split(" - ")[0] == preset["candidate"]]
            if len(matches) != 1:
                raise SetupError("choose_available_voice_id")
            args.voice = matches[0]
        if not args.voice:
            raise SetupError("choose_voice_or_profile")
        if not re.fullmatch(r"[a-zA-Z0-9_-]+", args.voice):
            raise SetupError("invalid_voice_id")
        route = "v1/text-to-speech/" + args.voice
        payload = {"text": text, "model_id": "eleven_multilingual_v2"}
        if preset:
            payload["voice_settings"] = {
                "speed": preset["speed"],
                "stability": preset["stability"],
                "similarity_boost": 0.75,
                "style": 0,
                "use_speaker_boost": True,
            }
        if args.language:
            payload["language_code"] = args.language
    else:
        route = "v1/sound-generation"
        payload = {"text": text, "model_id": "eleven_text_to_sound_v3"}
    out.parent.mkdir(parents=True, exist_ok=True)
    audio = request(route, payload)
    if not audio:
        raise SetupError("empty_audio")
    with out.open("xb") as file:
        file.write(audio)
    return "audio_saved"


def profiles():
    return json.loads(PROFILES.read_text(encoding="utf-8"))


def run(args):
    if args.action == "profiles":
        return profiles()
    if args.action == "open":
        url = PAGES[args.page]
        try:
            if sys.platform == "win32":
                os.startfile(url)
            elif not webbrowser.open_new_tab(url):
                return {"open_manually": url}
        except (OSError, webbrowser.Error):
            return {"open_manually": url}
        return "browser_requested"
    if args.action == "status":
        return "configured" if credential() else "missing"
    if args.action == "edit":
        return edit()
    if args.action in ("check", "voices"):
        return voices(args.action == "check")
    return generate(args)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="action", required=True)
    for action in ("status", "edit", "check", "voices", "profiles"):
        sub.add_parser(action)
    sub.add_parser("open").add_argument("page", choices=PAGES)
    for action in ("speak", "effect"):
        cmd = sub.add_parser(action)
        cmd.add_argument("input", type=Path)
        cmd.add_argument("output", type=Path)
        cmd.add_argument("--spend-credits", action="store_true", required=True)
        if action == "speak":
            cmd.add_argument("--voice", help="Use this voice ID instead of the preset candidate")
            cmd.add_argument("--profile", choices=profiles())
            cmd.add_argument("--language", choices=["de", "en"])
    try:
        print(json.dumps(run(parser.parse_args(argv)), ensure_ascii=False))
    except SetupError as exc:
        print(json.dumps({"error": str(exc)}))
        return 1
    except (OSError, ValueError):
        print('{"error":"local_file_or_editor_error"}')
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
