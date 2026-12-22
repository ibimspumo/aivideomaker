"""Local vertical shorts with a project-owned scene, edit and optional soundtrack."""

import argparse
import json
import math
import runpy
import shutil
import subprocess
import sys
import tempfile
import wave
from contextlib import closing
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT))

from engine.looks import configure
from engine.projector import NativeProjector


def load_edit(project):
    edit = json.loads((project / "edit.json").read_text(encoding="utf-8-sig"))
    previous = 0
    if not edit["shots"]:
        raise ValueError("At least one shot is required")
    for shot in edit["shots"]:
        if not previous < shot["until"] < math.inf:
            raise ValueError("Shot end times must increase")
        for camera in (shot["from"], shot["to"]):
            if len(camera) not in (7, 8) or not 0 < camera[6] < 180 or camera[:3] == camera[3:6]:
                raise ValueError("Expected eye, aim, vertical FOV and optional roll")
        previous = shot["until"]
    for start, end, text, y in edit.get("captions", []):
        if not (0 <= start < end <= previous and text.strip() and 0 < y < 1):
            raise ValueError("Invalid caption or time range")
    return edit


def compose(scene, edit, time):
    world = scene(time, edit)
    start = 0
    for shot in edit["shots"]:
        if start <= time < shot["until"]:
            world.dolly((time - start) / (shot["until"] - start), shot["from"], shot["to"])
            if "focus" in shot:
                world.meta["focus"] = shot["focus"]
            world.meta["time_seconds"] = time
            return world
        start = shot["until"]
    raise ValueError("Time outside edit")


def caption(image, edit, time):
    draw = ImageDraw.Draw(image)
    for start, end, line, y in edit.get("captions", []):
        if start <= time < end:
            words = [
                (word.lstrip("*"), "#ffda41" if word.startswith("*") else "white") for word in line.split()
            ]
            size = max(1, round(image.width * 0.092))
            font = ImageFont.truetype(str(ROOT / "engine/fonts/Barlow-ExtraBold.ttf"), size)
            length = font.getlength(line.replace("*", ""))
            if length > image.width * 0.87:
                font = font.font_variant(size=max(1, int(size * image.width * 0.87 / length)))
            space = font.getlength(" ")
            x = (image.width - sum(font.getlength(w) for w, _ in words) - space * (len(words) - 1)) / 2
            for word, color in words:
                draw.text(
                    (x, image.height * y),
                    word,
                    anchor="lm",
                    fill=color,
                    font=font,
                    stroke_width=max(1, round(font.size * 0.085)),
                    stroke_fill="#231321",
                )
                x += font.getlength(word) + space
    return image


def synthesize(path, effects, duration):
    rate = 48000
    mix = np.zeros(math.ceil(duration * rate))
    for start, length, low, high, gain in effects:
        if start < 0 or length <= 0:
            raise ValueError("Effect start and duration must be valid seconds")
        i = round(start * rate)
        target = mix[i : i + round(length * rate)]
        t = np.arange(len(target)) / rate
        phase = 2 * np.pi * (low * t + (high - low) * t * t / (2 * length))
        envelope = np.minimum(1, t / 0.006) * (1 - t / length) ** 1.5
        target += gain * envelope * (np.sin(phase) + 0.21 * np.sin(phase * 2))
    with wave.open(str(path), "wb") as stream:
        stream.setparams((1, 2, rate, 0, "NONE", ""))
        stream.writeframes((32767 * np.clip(mix, -1, 1)).astype("<i2").tobytes())


def encode(args, edit, size, frame, duration):
    fps = edit.get("fps", 30) if args.fps is None else args.fps
    count = math.ceil(round(duration * fps, 8))
    if not 1 <= fps <= 120 or count < 1:
        raise ValueError("Expected 1–120 fps and at least one frame")
    with tempfile.TemporaryDirectory(dir=args.output.parent) as temp:
        cmd = [
            "ffmpeg",
            "-v",
            "error",
            "-f",
            "rawvideo",
            "-pix_fmt",
            "rgb24",
            "-s",
            f"{size[0]}x{size[1]}",
            "-r",
            str(fps),
            "-i",
            "-",
        ]
        if not args.silent and (edit.get("audio") or edit.get("effects")):
            if edit.get("audio"):
                audio = args.project / edit["audio"]
                if not audio.is_file():
                    raise ValueError("Local audio file missing")
            else:
                audio = Path(temp) / "foley.wav"
                synthesize(audio, edit["effects"], args.start + duration)
            cmd += [
                "-ss",
                str(args.start),
                "-i",
                str(audio),
                "-map",
                "0:v",
                "-map",
                "1:a",
                "-af",
                "apad",
                "-t",
                str(count / fps),
                "-c:a",
                "aac",
            ]
        movie = Path(temp) / "short.mp4"
        cmd += [
            "-c:v",
            "libx264",
            "-pix_fmt",
            "yuv420p",
            "-crf",
            "16",
            "-movflags",
            "+faststart",
            "-y",
            str(movie),
        ]
        with subprocess.Popen(cmd, stdin=subprocess.PIPE) as proc:
            for i in range(count):
                proc.stdin.write(frame(args.start + i / fps).tobytes())
        if proc.returncode:
            raise RuntimeError("FFmpeg export failed")
        movie.replace(args.output)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="action", required=True)
    new = commands.add_parser("new")
    new.add_argument("project", type=Path, nargs="?")
    new.add_argument("-o", "--output", type=Path)
    for action in ("still", "render"):
        sub = commands.add_parser(action)
        sub.add_argument(
            "project",
            type=Path,
            nargs="?",
            default=HERE / "demo",
            help="Trusted local project directory (executes scene.py)",
        )
        sub.add_argument("--width", type=int, default=540)
        sub.add_argument("--look", choices=["high", "draft"], default="high")
        sub.add_argument("--start", "--at", type=float, default=0, help="Seconds")
        sub.add_argument("-o", "--output", type=Path, required=True)
        if action == "render":
            sub.add_argument("--duration", type=float)
            sub.add_argument("--fps", type=int)
            sub.add_argument("--silent", action="store_true")
    args = parser.parse_args(argv)
    try:
        if args.action == "new":
            if bool(args.project) == bool(args.output):
                parser.error("Choose one project path")
            destination = args.project or args.output
            destination.mkdir(parents=True, exist_ok=False)
            for name in ("edit.json", "scene.py"):
                shutil.copyfile(HERE / "demo" / name, destination / name)
            print(destination)
            return
        if args.output.exists():
            parser.error("Choose a new output file")
        if args.width < 18 or args.width % 2:
            parser.error("Use an even width of at least 18 pixels")
        if args.action == "render" and args.output.suffix.lower() != ".mp4":
            parser.error("Choose an MP4 output path")
        size = (args.width, round(args.width * 8 / 9) * 2)
        edit = load_edit(args.project)
        remaining = edit["shots"][-1]["until"] - args.start
        duration = getattr(args, "duration", None)
        if not 0 <= args.start < edit["shots"][-1]["until"] or (
            duration is not None and not 0 < duration <= remaining + 1e-8
        ):
            parser.error("Time outside edit")
        args.output.parent.mkdir(exist_ok=True, parents=True)
        scene = runpy.run_path(str(args.project / "scene.py"))["scene"]
        look = configure(args.look, overrides=[f"exposure={edit['lighting']['exposure']}"])
        with closing(NativeProjector(*size, look, layers=4)) as camera:

            def frame(t):
                rgb = camera.render(compose(scene, edit, t))
                return caption(Image.fromarray(rgb), edit, t)

            if args.action == "still":
                frame(args.start).save(args.output)
            else:
                encode(args, edit, size, frame, duration or remaining)
        print(args.output)
    except (OSError, ValueError, KeyError, TypeError, RuntimeError) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
