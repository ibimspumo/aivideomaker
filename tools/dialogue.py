"""Place completed local voice takes into exact slots. No synthesis or network calls."""

import argparse
import json
from pathlib import Path
import sys
import wave

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from sound import RATE, decode, gain, local_path


def assemble(project, output="dialogue.wav"):
    project = Path(project).resolve()
    plan = json.loads((project / "dialogue.json").read_text(encoding="utf-8-sig"))
    path = local_path(project, output)
    if path.suffix.lower() != ".wav" or path.exists():
        raise ValueError("Choose a new WAV file")
    length = plan["seconds"]
    if not 0 < length <= 3600 or not plan["takes"]:
        raise ValueError("Expected a duration up to one hour and at least one take")
    audio = np.zeros((round(RATE * length), 2), dtype=np.float32)
    for row in plan["takes"]:
        if not 0 <= row["start"] < row["end"] <= length:
            raise ValueError("Invalid take window")
        start, stop = (round(RATE * row[k]) for k in ("start", "end"))
        file = local_path(project, row["file"])
        take = decode(file, stop - start + RATE // 2)
        if len(take) > stop - start:
            raise ValueError(f"{file.name} exceeds its slot. Shorten the line or extend the edit.")
        audio[start : start + len(take)] += take * gain(row.get("db", 0))
    audio *= 0.84 / max(0.84, float(np.max(np.abs(audio))))
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("xb") as file, wave.open(file, "wb") as stream:
        stream.setparams((2, 2, RATE, 0, "NONE", "NONE"))
        stream.writeframes((audio * 32767).astype("<i2").tobytes())
    return path


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("project", type=Path)
    parser.add_argument("-o", "--output", default="dialogue.wav")
    args = parser.parse_args()
    try:
        print(assemble(args.project, args.output))
    except (OSError, ValueError, TypeError, KeyError) as exc:
        parser.error(str(exc))
