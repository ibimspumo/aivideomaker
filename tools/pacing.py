"""Report project timing in seconds, without importing scenes or opening a GPU."""

import argparse
import json
import math
import statistics
import subprocess
from pathlib import Path


def report(data):
    if not isinstance(data, dict):
        raise TypeError("Expected a JSON object")
    key = "sections" if "sections" in data else "shots"
    if not isinstance(data.get(key), list) or not data[key]:
        raise ValueError(f"Expected a nonempty {key} list")
    cuts, text, sounds, notes = [], [], [], []
    check = []
    end = 0.0

    def segment(name, until):
        nonlocal end
        if not math.isfinite(until) or until <= end:
            raise ValueError(f"Invalid end of {name} at {until}")
        cuts.append(
            {"name": name, "in": round(end, 4), "out": round(until, 4), "seconds": round(until - end, 4)}
        )
        end = until

    def caption(start, stop, words):
        if not isinstance(words, str):
            raise TypeError(f"Expected caption text at {start}")
        words = words.replace("*", "").strip()
        if not words:
            return
        if not 0 <= start < stop <= end + 1e-6:
            raise ValueError(f"Caption outside timeline at {start}")
        speed = len(words) / (stop - start)
        text.append(
            {"in": round(start, 4), "out": round(stop, 4), "text": words, "chars_per_second": round(speed, 1)}
        )
        if speed > 20 + 1e-6 or stop - start < 0.35 - 1e-6:
            check.append({"at": round(start, 4), "review": "Read this caption at phone size"})

    def local_lines(shot, start):
        # A shot starts with its caption. Each change replaces it, including an empty line.
        current = shot.get("caption", "")
        previous = start
        for i, (at, line) in enumerate(shot.get("lines", [])):
            when = start + at
            if not start <= when < end or (i and when <= previous):
                raise ValueError(f"Check local line at {at} s in shot starting at {start} s")
            if when > previous:
                caption(previous, when, current)
            current, previous = line, when
        caption(previous, end, current)

    def cue(t, name, start=0):
        if not start <= t < end:
            raise ValueError(f"Sound outside timeline at {t}")
        sounds.append([round(t, 4), name])

    if "sections" in data:
        if (
            not 30 <= data["bpm"] <= 300
            or type(data["beats_per_bar"]) is not int
            or not 2 <= data["beats_per_bar"] <= 12
        ):
            raise ValueError("Expected 30–300 bpm and 2–12 beats per bar")
        beat = 60 / data["bpm"]
        previous = None
        for row in data["sections"]:
            start = end
            segment(row["name"], start + len(row["chords"]) * beat * data["beats_per_bar"] / 2)
            if not row["hits"]:
                raise ValueError("Expected melody hits in each section")
            for i, (pos, note) in enumerate(row["hits"]):
                when = start + pos * beat
                if type(note) is not int or not 0 <= note <= 127:
                    raise ValueError("Expected a MIDI note from 0 to 127")
                if not start <= when < end or previous is not None and when <= previous:
                    raise ValueError("Check note order and section length")
                if previous is not None and when - previous < (0.65 if i == 0 else 0.18) - 1e-6:
                    check.append(
                        {
                            "at": round(when, 4),
                            "review": "Check rail transition" if i == 0 else "Check fast bounce",
                        }
                    )
                notes.append([round(when, 4), note])
                previous = when
    elif isinstance(data["shots"][0], list):
        for name, first, last in data["shots"]:
            if not (type(first) is type(last) is int and 0 <= first < last):
                raise ValueError(f"Check source ticks for {name}")
            segment(name, end + (last - first) / 30)
        for a, b, line, *_ in data.get("captions", []):
            caption(a / 30, b / 30, line)
        if not data.get("audio"):
            for at, name, *_ in data.get("sound", {}).get("effects", []):
                cue(at / 30, name)
    elif "seconds" in data["shots"][0]:
        for shot in data["shots"]:
            start = end
            segment(shot["scene"], start + shot["seconds"])
            local_lines(shot, start)
            for at, name, *_ in shot.get("cues", []):
                cue(start + at, name, start)
    else:
        for i, shot in enumerate(data["shots"]):
            start = end
            segment(shot.get("speaker", f"shot {i + 1}"), shot["until"])
            local_lines(shot, start)
        for a, b, line, *_ in data.get("captions", []):
            caption(a, b, line)
        for at, name, *_ in data.get("cues", []):
            cue(at, name)
        if not data.get("audio"):
            for fx in data.get("effects", []):
                cue(fx[0], "synth")
    return {
        "seconds": round(end, 4),
        "sections": len(cuts),
        "median_seconds": statistics.median(c["seconds"] for c in cuts),
        "cuts": cuts,
        "captions": text,
        "sounds": sounds,
        "notes": notes,
        "review": check,
    }


def inspect_video(path, expected):
    try:
        probe = subprocess.check_output(
            ["ffprobe", "-v", "error", "-show_streams", "-of", "json", str(Path(path).resolve())],
            stderr=subprocess.PIPE,
        )
    except FileNotFoundError as error:
        raise ValueError("Install ffprobe to inspect an export") from error
    except subprocess.CalledProcessError as error:
        raise ValueError(f"ffprobe cannot read {path}") from error
    streams = json.loads(probe)["streams"]
    video = next((s for s in streams if s["codec_type"] == "video"), None)
    if not video:
        raise ValueError(f"No video stream in {path}")
    audio = next((s for s in streams if s["codec_type"] == "audio"), None)
    x, y = map(int, video["avg_frame_rate"].split("/"))
    if x <= 0 or y <= 0:
        raise ValueError(f"Missing frame rate in {path}")
    fps = x / y
    issues = []
    if abs(video["width"] * 16 / 9 - video["height"]) > 1:
        issues.append("Expected portrait 9:16")
    if abs(float(video["duration"]) - expected) > 1 / fps + 0.001:
        issues.append("Video length differs by more than a frame")
    if audio and abs(float(audio["duration"]) - expected) > 0.05:
        issues.append("Check audio length")
    return {
        "width": video["width"],
        "height": video["height"],
        "fps": fps,
        "frames": video.get("nb_frames"),
        "video": video["codec_name"],
        "audio": audio["codec_name"] if audio else None,
        "issues": issues,
    }


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("project", type=Path)
    parser.add_argument("--check", type=Path, help="Inspect a full-length MP4 alongside its edit")
    args = parser.parse_args(argv)
    try:
        path = args.project
        if path.is_dir():
            paths = [
                path / name for name in ("score.json", "edit.json", "story.json") if (path / name).is_file()
            ]
            if len(paths) != 1:
                parser.error("Choose one edit.json, story.json or score.json")
            path = paths[0]
        result = report(json.loads(path.read_text(encoding="utf-8-sig")))
        if args.check:
            result["export"] = inspect_video(args.check, result["seconds"])
        print(json.dumps(result, ensure_ascii=False, indent=2))
    except KeyError as error:
        parser.error(f"Missing field in edit or export: {error}")
    except (ValueError, TypeError, AttributeError, IndexError, OSError, OverflowError) as error:
        parser.error(f"Cannot inspect edit or export: {error}")


if __name__ == "__main__":
    main()
