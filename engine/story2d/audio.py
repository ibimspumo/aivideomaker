"""Procedural stereo ambience and foley, optionally under a local narration."""

import subprocess
import wave
from math import tau

import numpy as np

RATE = 48000
CUES = ("bell", "step", "gust", "wake", "sting")


def soundtrack(book, seconds, root, target):
    n = round(seconds * RATE)
    rng = np.random.default_rng(819)
    t = np.arange(n) / RATE
    grid = np.arange(0, seconds + 0.02, 0.006)
    wind = np.interp(t, grid, rng.standard_normal(len(grid)))
    bed = (
        0.028 * np.sin(tau * 55 * t) + 0.024 * np.sin(tau * 55.32 * t) + 0.017 * wind
    ) * (0.8 + 0.2 * np.sin(t * 2))
    mix = np.stack((bed, np.roll(bed, 175)), axis=1)
    start = 0
    for shot in book["shots"]:
        for at, name, gain in shot.get("cues", []):
            if name not in CUES or not 0 <= at < shot["seconds"]:
                raise ValueError(f"invalid cue {name} at {at}")
            i = round((start + at) * RATE)
            u = t[: min(n - i, 6 * RATE)]
            noise = rng.normal(0, 1, len(u))
            if name == "bell":
                signal = sum(
                    np.sin(tau * f * u) * np.exp(-d * u) * a
                    for f, d, a in [
                        (147, 0.65, 0.26),
                        (294.7, 0.76, 0.19),
                        (352, 1.3, 0.10),
                        (451, 2, 0.07),
                        (605, 2.4, 0.07),
                        (879, 3, 0.04),
                        (1290, 8, 0.03),
                    ]
                )
                signal += 0.052 * noise * np.exp(-56 * u)
            elif name == "step":
                signal = 0.32 * np.sin(tau * (136 * u - 53 * u * u)) * np.exp(
                    -26 * u
                ) + 0.064 * noise * np.exp(-40 * u)
            elif name == "sting":
                signal = (
                    0.26 * np.sin(tau * (56 * u + 84 * (1 - np.exp(-2 * u))))
                    + 0.076 * np.sin(tau * 220 * u)
                    + 0.08 * np.sin(tau * 223 * u)
                ) * np.exp(-0.95 * u)
            else:
                speed = 5 if name == "gust" else 1.65
                signal = np.convolve(noise, np.ones(17) / 17, "same")[: len(u)]
                signal *= 0.64 * speed * u * np.exp(-speed * u)
            signal *= gain * np.minimum(1, u * 550)
            mix[i : i + len(u), 0] += signal
            mix[i : i + len(u), 1] += 0.89 * signal
            # First return from the opposite bank.
            echo = i + round(0.31 * RATE)
            if echo < n:
                tail = signal[: n - echo]
                mix[echo : echo + len(tail), 1] += tail * 0.21
        start += shot["seconds"]
    if book.get("voice"):
        raw = subprocess.check_output(
            [
                "ffmpeg",
                "-v",
                "error",
                "-i",
                str(root / book["voice"]),
                "-t",
                str(seconds),
                "-ac",
                "1",
                "-ar",
                str(RATE),
                "-f",
                "f32le",
                "-",
            ]
        )
        voice = np.frombuffer(raw, dtype="<f4")[:n]
        mix *= 0.53
        mix[: len(voice)] += voice[:, None]
    mix *= np.clip(np.minimum(t * 40, (seconds - t) * 3), 0, 1)[:, None]
    mix *= 0.84 / max(0.84, abs(mix).max())
    with wave.open(str(target), "wb") as stream:
        stream.setparams((2, 2, RATE, 0, "NONE", ""))
        stream.writeframes((mix * 32767).astype("<i2").tobytes())
