"""Mix the sound cues in a project's edit.json or replace audio without re-rendering."""

import argparse
import json
import math
import re
import subprocess
import tempfile
import wave
from functools import lru_cache
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urljoin, urlsplit
from urllib.request import HTTPRedirectHandler, Request, build_opener

import numpy as np

ROOT = Path(__file__).resolve().parent
CATALOG = ROOT / "research/sounds.jsonl"
CACHE = ROOT / "projects/sounds"
RATE = 48000
TICK = RATE // 30


class Button(HTMLParser):
    """Only take the main sound. Buttons below it are recommendations."""

    audio = None

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == "meta" and a.get("property") == "og:audio":
            self.audio = a.get("content")


def myinstants(url):
    parts = urlsplit(url)
    if parts.scheme != "https" or parts.netloc not in ("www.myinstants.com", "myinstants.com"):
        raise ValueError(f"Expected a Myinstants URL, got {url!r}")
    return parts.path


class MyinstantsRedirect(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        myinstants(newurl)
        return super().redirect_request(req, fp, code, msg, headers, newurl)


def download(url, limit):
    myinstants(url)
    request = Request(
        url, headers={"User-Agent": "AI-Video-Maker/0.1 (+https://github.com/ibimspumo/aivideomaker)"}
    )
    with build_opener(MyinstantsRedirect).open(request, timeout=20) as response:
        body = response.read(limit + 1)
        if not body or len(body) > limit:
            raise ValueError(f"Empty or oversized response from {url}")
        return body


def fetch_button(url, path):
    if "/instant/" not in myinstants(url):
        raise ValueError(f"Expected a Myinstants detail page, got {url!r}")
    page = Button()
    page.feed(download(url, 2_000_000).decode("utf-8", errors="replace"))
    audio = urljoin(url, page.audio or "")
    if not re.fullmatch(r"/media/sounds/[^/]+\.mp3", myinstants(audio), re.IGNORECASE):
        raise ValueError(f"Missing main MP3 at {url}")
    payload = download(audio, 20_000_000)
    path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=path.parent) as tmp:
        local = Path(tmp) / path.name
        local.write_bytes(payload)
        # A failed download should never become a cache hit on the next run.
        ffmpeg("-xerror", "-f", "mp3", "-i", local, "-map", "0:a:0", "-f", "null", "-")
        local.replace(path)


@lru_cache(maxsize=1)
def catalog():
    rows = (json.loads(row) for row in CATALOG.read_text("utf-8-sig").splitlines() if row.strip())
    return {row["id"]: row["url"] for row in rows}


def local_path(project, name):
    if not isinstance(name, str) or not name.strip():
        raise ValueError("Expected an audio file name")
    path = (project / name).resolve()
    if not path.is_relative_to(project):
        raise ValueError(f"Expected a file inside {project}, got {name!r}")
    return path


def effect(project, name, fetch):
    path = local_path(project, name)
    if path.suffix:
        return path
    if not re.fullmatch("[a-z0-9-]+", name) or name not in catalog():
        raise ValueError(f"Unknown sound ID {name!r}. Include the extension for a local file.")
    path = CACHE / (name + ".mp3")
    if not path.is_file():
        url = catalog()[name]
        if not fetch:
            raise FileNotFoundError(f"{path} missing. Use --fetch or supply the MP3 from {url}")
        print(f"{name}  {url}", flush=True)
        fetch_button(url, path)
    return path


def ffmpeg(*args):
    result = subprocess.run(
        ["ffmpeg", "-nostdin", "-v", "error", "-n", *args], capture_output=True, check=False
    )
    if result.returncode:
        raise ValueError(result.stderr.decode(errors="replace").strip())
    return result.stdout


def decode(path, samples):
    if not path.is_file():
        raise FileNotFoundError(path)
    raw = ffmpeg(
        "-protocol_whitelist",
        "file,pipe",
        "-i",
        path,
        "-map",
        "0:a:0",
        "-t",
        str(samples / RATE),
        "-ar",
        str(RATE),
        "-ac",
        "2",
        "-f",
        "f32le",
        "-",
    )
    data = np.frombuffer(raw, dtype="<f4").reshape(-1, 2)[:samples]
    if not len(data) or not np.isfinite(data).all():
        raise ValueError(f"No usable audio in {path}")
    return data


def gain(db):
    if type(db) not in (int, float) or not -100 <= db <= 24:
        raise ValueError(f"Expected a gain from -100 to +24 dB, got {db!r}")
    return 10 ** (db / 20)


def speech_envelope(voice):
    """10 ms RMS detector with a short lookahead and a 140 ms release."""
    block = RATE // 100
    padded = np.pad(voice, ((0, -len(voice) % block), (0, 0)))
    rms = np.sqrt(np.mean(padded.reshape(-1, block * 2) ** 2, axis=1))
    activity = np.clip((rms - 0.008) / 0.037, 0, 1)
    for i in range(1, len(activity)):
        activity[i] = max(activity[i], activity[i - 1] * math.exp(-1 / 14))
    for i in range(len(activity) - 2, -1, -1):
        activity[i] = max(activity[i], activity[i + 1] - 0.33)
    return np.interp(np.arange(len(voice)), np.arange(len(activity)) * block, activity).astype("f4")[:, None]


def duration(shots):
    ticks = 0
    for _, start, end in shots:
        if type(start) is not int or type(end) is not int or not 0 <= start < end:
            raise ValueError(f"Invalid shot interval {start!r} to {end!r}")
        ticks += end - start
    if not ticks:
        raise ValueError("Empty timeline")
    return ticks * TICK


def mix(project, output="mix.wav", fetch=False):
    project = Path(project).resolve()
    path = (project / output).resolve()
    if path.suffix.lower() != ".wav":
        raise ValueError("Choose a .wav output")
    if path.exists():
        raise FileExistsError(f"{path} exists. Choose a new version with -o")
    edit = json.loads((project / "edit.json").read_text("utf-8-sig"))
    size = duration(edit["shots"])
    spec = edit.get("sound", {})
    if not isinstance(spec, dict) or not any(spec.get(k) for k in ("voice", "music", "effects")):
        raise ValueError("Add sound.voice, sound.music or sound.effects to edit.json")
    duck = spec.get("ducking", True)
    if type(duck) is not bool:
        raise ValueError("sound.ducking must be true or false")
    voice = np.zeros((size, 2), "f4")
    if spec.get("voice"):
        take = decode(local_path(project, spec["voice"]), size)
        voice[: len(take)] = take * gain(spec.get("voice_db", 0))
    env = speech_envelope(voice) if duck and spec.get("voice") else None
    if spec.get("music"):
        music = decode(local_path(project, spec["music"]), size) * gain(spec.get("music_db", -16))
        if env is not None:
            music *= 1 - 0.72 * env[: len(music)]
        voice[: len(music)] += music
    cues = {}
    for tick, name, db, *trim in spec.get("effects", []):
        if type(tick) not in (int, float) or not 0 <= tick < size / TICK:
            raise ValueError(f"Effect outside the edit at tick {tick!r}")
        if trim and (len(trim) != 1 or type(trim[0]) is not int or not 0 <= trim[0] <= 60000):
            raise ValueError("Optional effect trim must be 0 to 60000 milliseconds")
        skip = (trim[0] if trim else 0) * (RATE // 1000)
        start = round(tick * TICK)
        if start >= size:
            raise ValueError("Effect starts past final sample")
        level = gain(db)
        cues.setdefault(effect(project, name, fetch), []).append((start, level, skip))
    for src, events in cues.items():
        # Decode a repeated effect once, independently of the order of its cues.
        clip = decode(src, max(size - start + skip for start, _, skip in events))
        for start, level, skip in events:
            if skip >= len(clip):
                raise ValueError(f"Trim exceeds duration of {src}")
            end = min(start + len(clip) - skip, size)
            part = clip[skip : skip + end - start] * level
            if env is not None:
                part *= 1 - 0.45 * env[start:end]
            voice[start:end] += part
    peak = float(np.max(np.abs(voice)))
    if not math.isfinite(peak):
        raise ValueError("Non-finite audio in mix")
    voice *= 32767 * gain(-1.5) / max(peak, gain(-1.5))
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("xb") as file, wave.open(file, "wb") as wav:
        wav.setparams((2, 2, RATE, 0, "NONE", "not compressed"))
        wav.writeframes(np.rint(voice).astype("<i2").tobytes())
    return path


def remix(video, audio, output):
    if output.suffix.lower() != ".mp4":
        raise ValueError("Choose a new .mp4 output")
    if output.exists():
        raise FileExistsError(output)
    output.parent.mkdir(parents=True, exist_ok=True)
    ffmpeg(
        "-i",
        video,
        "-i",
        audio,
        "-map",
        "0:v:0",
        "-map",
        "1:a:0",
        "-c:v",
        "copy",
        "-c:a",
        "aac",
        "-b:a",
        "256k",
        "-movflags",
        "+faststart",
        output,
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("project", type=Path)
    parser.add_argument("--fetch", action="store_true", help="Download only missing Myinstants cues")
    parser.add_argument("-o", "--output", default="mix.wav", help="New WAV, relative to project or absolute")
    parser.add_argument("--remix", type=Path, help="Reuse an existing full-length MP4 video stream")
    parser.add_argument("--video-output", type=Path, help="New MP4 with replaced audio")
    args = parser.parse_args()
    if bool(args.remix) != bool(args.video_output):
        parser.error("Use --remix and --video-output together")
    if args.remix and (not args.remix.is_file() or args.video_output.exists()):
        parser.error("Choose an existing input video and a new video output")
    try:
        path = mix(args.project, args.output, args.fetch)
        print(path)
        if args.remix:
            remix(args.remix, path, args.video_output)
            print(args.video_output)
    except (ValueError, KeyError, TypeError, OSError) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
