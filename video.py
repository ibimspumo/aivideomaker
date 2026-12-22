"""List video formats or forward arguments to one format's own command line."""

import argparse
import json
import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def describe(manifest):
    """Inspect only data. Never load a renderer or a project to discover formats."""
    slug = manifest.parent.name
    data = json.loads(manifest.read_text(encoding="utf-8-sig"))
    if not isinstance(data, dict) or not all(
        isinstance(data.get(key), str) and data[key].strip() for key in ("name", "entry")
    ):
        raise ValueError(f"{manifest} needs name and entry strings")
    entry = Path(data["entry"])
    script = (ROOT / entry).resolve()
    if (
        entry.anchor
        or ".." in entry.parts
        or script.parent not in (ROOT, manifest.parent)
        or script.suffix != ".py"
        or not script.is_file()
    ):
        raise ValueError(f"{manifest} must name a Python file in the repo root or its own format folder")
    skill = Path("skills") / slug / "SKILL.md"
    return {
        "id": slug,
        "name": data["name"],
        "entry": entry.as_posix(),
        "skill": skill.as_posix() if (ROOT / skill).is_file() else None,
    }


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    formats = {p.parent.name: p for p in sorted((ROOT / "formats").glob("*/format.json"))}
    parser = argparse.ArgumentParser(description=__doc__, usage="%(prog)s {list,FORMAT} [arguments ...]")
    parser.add_argument("format", choices=["list", *formats])
    slug = parser.parse_args(argv[:1]).format
    try:
        if slug == "list":
            if argv[1:]:
                parser.error("list takes no arguments")
            print(json.dumps([describe(path) for path in formats.values()], indent=2))
            return 0
        selected = describe(formats[slug])
    except (OSError, ValueError) as exc:
        parser.error(str(exc))

    # Keep relative project paths anchored to the caller's working directory.
    env = os.environ.copy()
    env["PYTHONPATH"] = os.pathsep.join(filter(None, [str(ROOT), env.get("PYTHONPATH")]))
    return subprocess.call([sys.executable, ROOT / selected["entry"], *argv[1:]], env=env)


if __name__ == "__main__":
    raise SystemExit(main())
