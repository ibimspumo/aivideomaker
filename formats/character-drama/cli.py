"""Character Drama • local film projects and native 9:16 renders."""

import argparse
import json
import math
import shutil
import subprocess
import sys
import tempfile
import wave
from contextlib import closing
from pathlib import Path

import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))
sys.path.insert(0, str(HERE))

from drama_scene import caption, stage

from engine.looks import configure
from engine.projector import NativeProjector


def validate(data):
    def timeline(keys, width):
        previous = -1
        if not keys or keys[0][0] != 0:
            raise ValueError("Bewegung muss bei 0 s beginnen")
        for key in keys:
            if len(key) != width or key[0] <= previous or not all(map(math.isfinite, key)):
                raise ValueError(f"Erwarte aufsteigende Marken mit {width} Werten")
            previous = key[0]

    timeline(data["set"]["doors"], 2)
    if any(not 0 <= k[1] <= 1 for k in data["set"]["doors"]):
        raise ValueError("Türöffnung zwischen 0 und 1 wählen")
    for actor in data["cast"].values():
        if "copy" in actor:
            original = data["cast"][actor["copy"]]
            if "copy" in original:
                raise ValueError("Kopien müssen auf eine Originalfigur verweisen")
            actor = original | actor
        if (
            actor["style"] not in ("cap", "buns", "crew", "bob")
            or len(actor["position"]) != 3
            or not all(map(math.isfinite, [*actor["position"], actor["yaw"]]))
        ):
            raise ValueError("Ungültige Figur")
        timeline(actor["pose"], 7)
        if any(abs(k[4]) > 1 or not 0 <= k[5] <= 1 or not 0 <= k[6] <= 1 for k in actor["pose"]):
            raise ValueError("Blick, Alarm oder Arm außerhalb des Bereichs")
    if len(data["cast"]) > 12:
        raise ValueError("Bis zu zwölf Rollen pro Set")
    for target, keys in [(data["set"], ("wall", "trim", "light", "backlight"))] + [
        (a, ("coat", "accent", "skin", "eyes", "hair")) for a in data["cast"].values()
    ]:
        for key in keys:
            if key not in target and "copy" in target:
                continue
            if not isinstance(target[key], str) or len(bytes.fromhex(target[key])) != 3:
                raise ValueError(f"{key} als sechsstellige RGB-Farbe angeben")
    duration = 0
    for shot in data["shots"]:
        for camera in [shot["from"], shot.get("to", shot["from"])]:
            if (
                len(camera) not in (7, 8)
                or not all(map(math.isfinite, camera))
                or not 1 < camera[6] < 179
                or (camera[0], camera[2]) == (camera[3], camera[5])
            ):
                raise ValueError("Kameraposition, Ziel und Bildwinkel prüfen")
        if not duration < shot["until"] < math.inf:
            raise ValueError("Schnittzeiten müssen aufsteigen")
        for role in ("speaker", "point"):
            if role in shot and shot[role] not in data["cast"]:
                raise ValueError("Unbekannte Rolle")
        previous = -1
        for time, text in shot.get("lines", []):
            if not previous < time < shot["until"] - duration or time < 0 or not isinstance(text, str):
                raise ValueError("Textzeiten relativ zum Schnitt in aufsteigender Folge angeben")
            previous = time
        duration = shot["until"]
    if not duration:
        raise ValueError("Keine Einstellungen")
    for start, sound in data.get("cues", []):
        if not 0 <= start < duration or sound not in ("bell", "pulse", "slide"):
            raise ValueError("Tonmarke prüfen")
    return duration


def soundtrack(path, duration, cues):
    """Synthesize the lift motor, warning chime, door and impact locally."""
    rate = 48000
    t = np.arange(round(duration * rate)) / rate

    def tone(cycles):
        return np.sin(2 * np.pi * cycles)

    audio = 0.055 * tone(48 * t + 0.19 * tone(0.65 * t)) + 0.025 * tone(96.8 * t)
    rng = np.random.default_rng(42)
    for start, cue in cues:
        i = round(start * rate)
        x = t[: min(len(t) - i, 2 * rate)]
        if cue == "bell":
            signal = 0.22 * (tone(790 * x) + 0.54 * tone(1185 * x)) * np.exp(-3.3 * x)
        elif cue == "pulse":
            signal = 0.51 * tone(46 * x - 1.6 * np.exp(-30 * x)) * np.exp(-4 * x)
        else:
            noise = np.convolve(rng.normal(size=len(x)), np.ones(29) / 29, mode="full")[: len(x)]
            signal = (0.32 * noise + 0.15 * tone(94 * x + 16 * x * x)) * np.sin(
                np.pi * np.minimum(x / 1.35, 1)
            ) ** 2
        audio[i : i + len(x)] += signal * np.minimum(x * 200, 1)
    audio *= np.clip(np.minimum(t, duration - t) * 16, 0, 1)
    with wave.open(str(path), "wb") as stream:
        stream.setparams((1, 2, rate, 0, "NONE", ""))
        stream.writeframes((np.clip(audio, -1, 1) * 32766).astype("<i2").tobytes())


def render(args, data, duration, frame, height):
    with tempfile.TemporaryDirectory(dir=args.output.parent) as tmp:
        movie = Path(tmp) / "scene.mp4"
        cmd = [
            "ffmpeg",
            "-v",
            "error",
            "-f",
            "rawvideo",
            "-pix_fmt",
            "rgb24",
            "-s",
            f"{args.width}x{height}",
            "-r",
            str(args.fps),
            "-i",
            "-",
        ]
        if not args.silent:
            sound = Path(tmp) / "lift.wav"
            soundtrack(sound, duration, data.get("cues", []))
            cmd += ["-i", str(sound)]
            if args.voice:
                cmd += [
                    "-i",
                    str(args.voice.resolve()),
                    "-filter_complex",
                    "[1:a][2:a]amix=inputs=2:duration=first:weights='0.45 1':normalize=0,alimiter=limit=0.9:level=0[a]",
                    "-map",
                    "0:v:0",
                    "-map",
                    "[a]",
                ]
            cmd += ["-c:a", "aac", "-b:a", "160k"]
        cmd += [
            "-c:v",
            "libx264",
            "-crf",
            "16",
            "-pix_fmt",
            "yuv420p",
            "-vf",
            "scale=in_range=pc:out_range=tv:out_color_matrix=bt709,setsar=1",
            "-colorspace",
            "bt709",
            "-color_primaries",
            "bt709",
            "-color_trc",
            "bt709",
            "-movflags",
            "+faststart",
            str(movie),
        ]
        with subprocess.Popen(cmd, stdin=subprocess.PIPE) as encoder:
            for i in range(math.ceil(duration * args.fps)):
                encoder.stdin.write(frame(i / args.fps).tobytes())
        if encoder.returncode:
            raise RuntimeError("FFmpeg-Export fehlgeschlagen")
        shutil.move(movie, args.output)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="action", required=True)
    commands.add_parser("new").add_argument("project", type=Path)
    for action in ("still", "render"):
        sub = commands.add_parser(action)
        sub.add_argument("project", type=Path, nargs="?", default=HERE / "demo.json")
        sub.add_argument("--width", type=int, default=540)
        sub.add_argument("--look", choices=["draft", "high"], default="high")
        sub.add_argument("-o", "--output", type=Path, required=True)
        sub.add_argument("--clean", action="store_true")
        if action == "still":
            sub.add_argument("--time", type=float, default=0, help="Sekunden")
        else:
            sub.add_argument("--fps", type=int, default=30)
            audio = sub.add_mutually_exclusive_group()
            audio.add_argument("--silent", action="store_true")
            audio.add_argument("--voice", type=Path, help="Lokale, fertig geschnittene Sprachaufnahme")
    args = parser.parse_args(argv)
    try:
        if args.action == "new":
            args.project.mkdir(parents=True, exist_ok=True)
            edit = args.project / "edit.json"
            with edit.open("xb") as dst:
                dst.write((HERE / "demo.json").read_bytes())
            print(edit)
            return
        path = args.project / "edit.json" if args.project.is_dir() else args.project
        data = json.loads(path.read_text("utf-8-sig"))
        duration = validate(data)
        if args.width < 90 or args.width % 2:
            parser.error("--width braucht eine gerade Zahl ab 90")
        height = round(args.width * 8 / 9) * 2
        if args.action == "still":
            if not 0 <= args.time < duration:
                parser.error(f"--time muss zwischen 0 und < {duration} s liegen")
        elif not 1 <= args.fps <= 120 or args.output.suffix.lower() != ".mp4":
            parser.error("MP4 und 1 bis 120 fps wählen")
        elif args.voice and not args.voice.is_file():
            parser.error("Sprachaufnahme fehlt")
        if args.output.exists():
            parser.error("Ausgabe existiert bereits")
        args.output.parent.mkdir(exist_ok=True, parents=True)
        look = configure(args.look, overrides=["aperture=0.019", "lamp_scattering=0.035", "scattering=0.06"])
        noir = data["set"].get("tone") == "noir"
        with closing(NativeProjector(args.width, height, look, layers=32, ink=noir)) as projector:

            def frame(t):
                world, line = stage(data, t)
                image = Image.fromarray(projector.render(world))
                return image if args.clean else caption(image, line, noir)

            if args.action == "still":
                frame(args.time).save(args.output)
            else:
                render(args, data, duration, frame, height)
        print(args.output)
    except (OSError, ValueError, TypeError, KeyError, IndexError, RuntimeError) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
