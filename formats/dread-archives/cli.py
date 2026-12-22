"""Dread Archives | illustrated ghost stories in portrait format."""

import argparse
import json
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))

from PIL import Image
from scenes import SCENES

from engine.story2d import Stage, duration
from engine.story2d.export import render


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="action", required=True)
    new = commands.add_parser("new", help="copy the editable demo to a project")
    new.add_argument("project", type=Path)
    for name in ("still", "render"):
        cmd = commands.add_parser(name)
        cmd.add_argument(
            "project",
            nargs="?",
            type=Path,
            help="directory with story.json (omit for demo)",
        )
        cmd.add_argument("-o", "--output", type=Path)
        cmd.add_argument("--width", type=int, default=540)
        if name == "still":
            cmd.add_argument(
                "--time", "-t", type=float, default=0, help="seconds since start"
            )
        else:
            cmd.add_argument("--fps", type=int, choices=(12, 24, 30), default=24)
    args = parser.parse_args()
    demo = HERE / "demo.json"
    try:
        if args.action == "new":
            args.project.mkdir(parents=True, exist_ok=True)
            out = args.project / "story.json"
            with out.open("xb") as f:
                f.write(demo.read_bytes())
        else:
            src = args.project / "story.json" if args.project else demo
            book = json.loads(src.read_text(encoding="utf-8-sig"))
            total = duration(book, SCENES)
            folder = args.project or Path("projects/dread-demo")
            suffix = ".png" if args.action == "still" else ".mp4"
            out = args.output or folder / ("preview" + suffix)
            if out.exists():
                parser.error("Choose a new output file")
            if out.suffix.lower() != suffix:
                raise ValueError(f"expected output extension {suffix}")
            out.parent.mkdir(parents=True, exist_ok=True)
            if args.action == "still":
                if not 0 <= args.time < total:
                    raise ValueError(f"time must be in [0, {total})")
                pixels = Stage(args.width).frame(book, args.time, SCENES, src.parent)
                Image.fromarray(pixels).convert("RGB").save(out)
            else:
                render(book, SCENES, src.parent, out, args.width, args.fps)
        print(out)
    except (
        OSError,
        ValueError,
        TypeError,
        KeyError,
        subprocess.CalledProcessError,
    ) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
