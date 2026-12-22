"""Stream frames into FFmpeg. Publish the destination only on success."""

import subprocess
from math import ceil
from pathlib import Path
from tempfile import TemporaryDirectory

from . import Stage, duration
from .audio import soundtrack


def render(book, scenes, root, output, width, fps=24):
    length = duration(book, scenes)
    stage = Stage(width)
    w, h = stage.size
    output.parent.mkdir(exist_ok=True, parents=True)
    with TemporaryDirectory(dir=output.parent) as tmp:
        wav, mp4 = Path(tmp) / "score.wav", Path(tmp) / "cut.mp4"
        soundtrack(book, length, root, wav)
        cmd = [
            "ffmpeg",
            "-v",
            "error",
            "-f",
            "rawvideo",
            "-pix_fmt",
            "rgba",
            "-s",
            f"{w}x{h}",
            "-r",
            str(fps),
            "-i",
            "pipe:0",
            "-i",
            str(wav),
            "-c:v",
            "libx264",
            "-preset",
            "fast",
            "-crf",
            "17",
            "-pix_fmt",
            "yuv420p",
            "-c:a",
            "aac",
            "-b:a",
            "160k",
            "-movflags",
            "+faststart",
            str(mp4),
        ]
        with subprocess.Popen(cmd, stdin=subprocess.PIPE) as proc:
            for i in range(ceil(length * fps - 1e-8)):
                proc.stdin.write(stage.frame(book, i / fps, scenes, root))
        if proc.returncode:
            raise subprocess.CalledProcessError(proc.returncode, cmd)
        mp4.replace(output)
