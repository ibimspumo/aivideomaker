"""Local command line for the In This Town format."""

import argparse
import json
import runpy
import shutil
import subprocess
import sys
import tempfile
from contextlib import closing, contextmanager
from pathlib import Path

ROOT = Path(__file__).resolve().parent
FORMAT = ROOT / "formats" / "roblox-in-this-town"
sys.path.insert(0, str(FORMAT / "engine"))

from PIL import Image
from timeline import Renderer, Timeline

from engine.looks import PRESETS, configure


def export(renderer, args, start, end, path):
    width = args.width
    height = width * 16 // 9
    cmd = [
        "ffmpeg",
        "-v",
        "error",
        "-f",
        "rawvideo",
        "-pix_fmt",
        "rgb24",
        "-s",
        f"{width}x{height}",
        "-r",
        str(args.fps),
        "-i",
        "-",
    ]
    if renderer.plan.audio:
        cmd += [
            "-ss",
            str(start / 30),
            "-i",
            str(renderer.plan.audio),
            "-map",
            "0:v:0",
            "-map",
            "1:a:0",
            "-af",
            "apad",
            "-t",
            str((end - start) / 30),
            "-c:a",
            "aac",
            "-b:a",
            "256k",
            "-ar",
            "48000",
        ]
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
        str(path),
    ]
    with subprocess.Popen(cmd, stdin=subprocess.PIPE) as encoder:
        for i in range(start * args.fps // 30, end * args.fps // 30):
            image = renderer.picture(i * 30 / args.fps, args.blur, args.clean)
            encoder.stdin.write(image.tobytes())
    if encoder.returncode:
        raise RuntimeError("FFmpeg export failed")


@contextmanager
def prepare_audio(plan, args):
    if args.silent:
        plan.audio = None
    elif args.action == "render" and plan.sound and not plan.audio:
        from sound import mix

        with tempfile.TemporaryDirectory(dir=plan.folder) as temp:
            plan.audio = mix(plan.folder, Path(temp).name + "/mix.wav", args.fetch)
            yield
        return
    yield


def main(template_dir=None):
    parser = argparse.ArgumentParser(description=template_dir.name if template_dir else __doc__)
    parser.add_argument("action", choices=["catalog", "new", "sheet", "still", "render"])
    if not template_dir:
        parser.add_argument("--template", choices=["performance", "classic"], default="performance")
    parser.add_argument("--look", choices=["legacy", *PRESETS], default="high")
    parser.add_argument("--silent", action="store_true", help="Render without sound")
    parser.add_argument("--fetch", action="store_true", help="Fetch missing Myinstants cues for this cut")
    parser.add_argument("--settings", type=Path, help="JSON file of look overrides")
    parser.add_argument("--materials", type=Path, help="Additional PBR surfaces in JSON")
    parser.add_argument("--environment", type=Path, help="2:1 environment for image-based lighting")
    parser.add_argument("--set", dest="overrides", action="append", default=[], metavar="KEY=VALUE")
    parser.add_argument("project", nargs="?", type=Path, help="directory with edit.json")
    parser.add_argument("-o", "--output", type=Path)
    parser.add_argument("--width", type=int, default=540)
    parser.add_argument("--fps", type=int, default=30, choices=[30, 60])
    parser.add_argument("--ss", type=float)
    parser.add_argument("--blur", type=int, default=0, choices=range(4))
    parser.add_argument("--scenes", action="store_true", help="execute trusted scenes.py from the project")
    parser.add_argument("--clean", action="store_true")
    parser.add_argument("--start", type=int, default=0)
    parser.add_argument("--end", type=int)
    args = parser.parse_args()
    if args.action == "catalog":
        from performance import CATALOG
        from timeline import PRESETS as shots

        if template_dir:
            shots = {
                **shots,
                **{key: "custom" for key in runpy.run_path(str(template_dir / "scenes.py"))["SCENES"]},
            }
        print(json.dumps({**CATALOG, "shots": shots, "looks": [*PRESETS, "legacy"]}, indent=2))
        return
    if args.action == "new":
        if not args.project:
            parser.error("Choose a new project directory, e.g. projects/episode-01")
        args.project.mkdir(parents=True, exist_ok=False)
        source = template_dir or FORMAT
        template = (
            "edit.json"
            if template_dir
            else ("performance.json" if args.template == "performance" else "demo.json")
        )
        shutil.copyfile(source / template, args.project / "edit.json")
        shutil.copyfile(source / "scenes.py", args.project / "scenes.py")
        print(args.project / "edit.json")
        return
    if args.scenes and not args.project:
        parser.error("--scenes requires a project")
    from stage import load_materials

    try:
        if args.project and (args.project / "materials.json").is_file():
            load_materials(args.project / "materials.json")
        if args.materials:
            load_materials(args.materials)
    except (ValueError, TypeError, OSError) as exc:
        parser.error(str(exc))
    # A project's Python code is opt-in. Otherwise use the built-in shot library.
    scene_dir = args.project if args.scenes else template_dir
    scenes = runpy.run_path(str(scene_dir / "scenes.py"))["SCENES"] if scene_dir else None
    project = args.project or template_dir
    plan = Timeline(project / "edit.json" if project else FORMAT / "demo.json", scenes)
    start = args.start
    end = args.end if args.end is not None else plan.length
    if not 0 <= start < end <= plan.length:
        parser.error(f"Choose a range within [0, {plan.length})")
    if args.width < 144 or args.width % 18 or (args.ss is not None and not 1 <= args.ss <= 4):
        parser.error("Use a width divisible by 18 (min 144) and 1 <= ss <= 4")
    settings = None
    if args.look != "legacy":
        if args.ss is not None:
            args.overrides.append(f"ss={args.ss}")
        try:
            settings = configure(args.look, args.settings, args.overrides)
        except (ValueError, TypeError, OSError) as exc:
            parser.error(str(exc))
    elif args.settings or args.overrides or args.environment or args.materials:
        parser.error("Select a native --look to configure effects.")
    sheet = args.action == "sheet"
    still = args.action == "still"
    if args.action == "render" and not shutil.which("ffmpeg"):
        parser.error("Install FFmpeg with libx264 or use sheet for a contact sheet")
    folder = args.project or ROOT / "output"
    filename = "sheet.jpg" if sheet else "still.png" if still else "preview.mp4"
    target = args.output or folder / filename
    if target.suffix.lower() != Path(filename).suffix:
        parser.error("Choose .jpg for sheet, .png for still or .mp4 for render")
    if target.exists():
        parser.error(f"{target} exists. Choose a new version with -o")
    target.parent.mkdir(parents=True, exist_ok=True)
    with (
        prepare_audio(plan, args),
        closing(Renderer(plan, args.width, args.ss or 1, settings)) as renderer,
        tempfile.TemporaryDirectory(dir=target.parent) as tmp,
    ):
        print(renderer.gpu.ctx.info["GL_RENDERER"], flush=True)
        if args.environment:
            renderer.gpu.device.environment(args.environment)
        path = Path(tmp) / target.name
        if still:
            renderer.picture(start, args.blur, args.clean).save(path)
        elif sheet:
            board = Image.new("RGB", (4 * args.width, 2 * args.width * 16 // 9))
            for i in range(8):
                tick = start + (end - start) * (2 * i + 1) // 16
                img = renderer.picture(tick, args.blur, args.clean)
                board.paste(img, (i % 4 * img.width, i // 4 * img.height))
            board.save(path, quality=94)
        else:
            export(renderer, args, start, end, path)
        path.rename(target)
    print(target.resolve())


if __name__ == "__main__":
    main()
