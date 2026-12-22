"""Vertical music visualizer. Run through video.py marble-music."""

import argparse
import json
import shutil
import subprocess
import tempfile
import wave
from contextlib import closing
from pathlib import Path

from PIL import Image

from engine import softboxes
from engine.looks import PRESETS, configure
from engine.projector import NativeProjector
from score import RATE, load, synthesize
from visuals import Wall, overlay

DEMO = Path(__file__).with_name("demo.json")


def export(path, render, music, score, width, height, fps):
    with tempfile.TemporaryDirectory() as tmp:
        if music is None:
            music = Path(tmp) / "music.wav"
            samples = synthesize(score)
            with wave.open(str(music), "wb") as wav:
                wav.setparams((2, 2, RATE, 0, "NONE", "NONE"))
                wav.writeframes((samples * 32767).astype("<i2").tobytes())
        cmd = [
            "ffmpeg",
            "-v",
            "error",
            "-n",
            "-f",
            "rawvideo",
            "-pix_fmt",
            "rgb24",
            "-s",
            f"{width}x{height}",
            "-r",
            str(fps),
            "-i",
            "-",
            "-i",
            str(music),
            "-map",
            "0:v",
            "-map",
            "1:a:0",
            "-af",
            "apad",
            "-t",
            str(score.duration),
            "-c:v",
            "libx264",
            "-crf",
            "16",
            "-pix_fmt",
            "yuv420p",
            "-c:a",
            "aac",
            "-b:a",
            "256k",
            "-ar",
            "48000",
            "-movflags",
            "+faststart",
            str(path),
        ]
        with subprocess.Popen(cmd, stdin=subprocess.PIPE) as encoder:
            for i in range(round(score.duration * fps)):
                encoder.stdin.write(render(i / fps).tobytes())
        if encoder.returncode:
            raise RuntimeError("FFmpeg export failed")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=["new", "still", "render"])
    parser.add_argument("project", nargs="?", type=Path)
    parser.add_argument("--look", choices=PRESETS, default="high")
    parser.add_argument("--set", action="append", default=[])
    parser.add_argument("--width", type=int, default=720)
    parser.add_argument("--fps", type=int, choices=[24, 25, 30, 50, 60], default=60)
    parser.add_argument("--at", type=float, default=0)
    parser.add_argument("--music", type=Path, help="Local soundtrack aligned to the score, from 0 s")
    parser.add_argument("-o", "--output", type=Path)
    args = parser.parse_args()
    if args.command == "new":
        if not args.project or args.project.exists():
            parser.error("Choose a new project directory")
        args.project.mkdir(parents=True)
        shutil.copyfile(DEMO, args.project / "score.json")
        print(args.project / "score.json")
        return
    path = args.project / "score.json" if args.project else DEMO
    score = load(path)
    data = json.loads(path.read_text(encoding="utf-8-sig"))
    mode = data.get("mode", "countdown")
    years = data.get("years", [])
    if mode not in ("clean", "countdown", "timeline", "solo"):
        parser.error("Use clean, solo, countdown or timeline")
    if mode == "timeline" and (len(years) != len(score.sections) or len(years) > 8):
        parser.error("Timeline needs one year per section (max 8)")
    if args.width < 144 or args.width % 18 or not 0 <= args.at < score.duration:
        parser.error("Width must be a multiple of 18, at least 144. Check --at in seconds.")
    still = args.command == "still"
    out = args.output or Path("output/marble" + (".png" if still else ".mp4"))
    if out.exists() or (args.music and not args.music.is_file()):
        parser.error("Choose a new output and an existing audio track")
    out.parent.mkdir(parents=True, exist_ok=True)
    look = configure(
        args.look,
        overrides=[
            "ground_contact=0",
            "scattering=0",
            "lamp_shadows=0",
            "bloom_strength=0.46",
            "aperture=0.075",
            *args.set,
        ],
    )
    width, height = args.width, args.width * 16 // 9
    wall = Wall(score)
    with closing(NativeProjector(width, height, look, layers=2)) as renderer:
        renderer.device.environment_rgb(softboxes.studio(256))

        def render(t):
            return overlay(renderer.render(wall.scene(t)), score, t, mode, years)

        if still:
            Image.fromarray(render(args.at)).save(out)
        else:
            export(out, render, args.music, score, width, height, args.fps)
    print(out.resolve())


if __name__ == "__main__":
    main()
