"""Check this checkout and produce a local setup sheet without creating an episode."""

import argparse
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def compiler_available():
    if sys.platform == "win32":
        locator = (
            Path(os.environ.get("ProgramFiles(x86)", r"C:\Program Files (x86)"))
            / "Microsoft Visual Studio/Installer/vswhere.exe"
        )
        if not locator.is_file():
            return False
        probe = subprocess.run(
            [
                locator,
                "-latest",
                "-products",
                "*",
                "-requires",
                "Microsoft.VisualStudio.Component.VC.Tools.x86.x64",
                "-property",
                "installationPath",
            ],
            capture_output=True,
        )
        return probe.returncode == 0 and bool(probe.stdout.strip())
    return sys.platform.startswith("linux") and bool(shutil.which("cc") and shutil.which("c++"))


def graphics():
    import moderngl

    try:
        ctx = moderngl.create_standalone_context(require=430)
        try:
            return ctx.info["GL_RENDERER"]
        finally:
            ctx.release()
    except Exception:
        return None


def inspect():
    state = {}
    for app in ("git", "uv", "ffmpeg", "ffprobe"):
        name = shutil.which(app)
        state[app] = bool(name)
        if name:
            try:
                result = subprocess.run(
                    [name, "-version" if app.startswith("ff") else "--version"],
                    capture_output=True,
                    timeout=15,
                )
                state[app] = result.returncode == 0
            except (OSError, subprocess.TimeoutExpired):
                state[app] = False
    state["libx264"] = False
    if state["ffmpeg"]:
        result = subprocess.run(["ffmpeg", "-hide_banner", "-encoders"], capture_output=True)
        state["libx264"] = b"libx264" in result.stdout.split()
    state["cpp"] = compiler_available()
    state["opengl43"] = graphics()
    return state


def next_sheet(folder):
    target = folder / "setup.jpg"
    suffix = 1
    while target.exists():
        suffix += 1
        target = folder / f"setup-{suffix}.jpg"
    return target


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="Report tools only")
    args = parser.parse_args()
    state = inspect()
    print(json.dumps(state), flush=True)
    if not args.check:
        for folder in ("projects", "output"):
            (ROOT / folder).mkdir(exist_ok=True)
        subprocess.run(["uv", "run", "--locked", "research.py", "init"], cwd=ROOT, check=True)
        if state["opengl43"] and state["cpp"]:
            target = next_sheet(ROOT / "output")
            subprocess.run(
                ["uv", "run", "--locked", "town.py", "sheet", "--width", "270", "-o", target],
                cwd=ROOT,
                check=True,
            )
            print(json.dumps({"sheet": str(target)}))
    return 0 if all(state.values()) else 2


if __name__ == "__main__":
    raise SystemExit(main())
