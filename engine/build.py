"""Build the native renderer with a reproducible OpenGL loader."""

import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "output/native"


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    glad = OUT / "glad"
    subprocess.run(
        [
            "uv",
            "tool",
            "run",
            "--python",
            sys.executable,
            "--from",
            "glad2==2.0.8",
            "glad",
            "--quiet",
            "--api",
            "gl:core=4.3",
            "--extensions=",
            "--out-path",
            str(glad),
            "--reproducible",
            "c",
            "--loader",
        ],
        cwd=ROOT,
        check=True,
    )
    if os.name == "nt":
        subprocess.run(["cmd.exe", "/d", "/c", "engine\\native\\compile.cmd"], cwd=ROOT, check=True)
    elif sys.platform.startswith("linux"):
        subprocess.run(["cc", "-O2", "-fPIC", "-Iglad/include", "-c", "glad/src/gl.c"], cwd=OUT, check=True)
        subprocess.run(
            [
                "c++",
                "-std=c++17",
                "-O3",
                "-shared",
                "-fPIC",
                "-Iglad/include",
                str(ROOT / "engine/native/renderer.cpp"),
                "gl.o",
                "-ldl",
                "-o",
                "renderer.so",
            ],
            cwd=OUT,
            check=True,
        )
    else:
        raise SystemExit("Native backend requires OpenGL 4.3 on Windows or Linux.")


if __name__ == "__main__":
    main()
