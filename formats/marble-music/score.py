"""Use one beat grid for the marble contacts and an original stereo arrangement."""

import json
import math
from dataclasses import dataclass
from pathlib import Path

import numpy as np

RATE = 48_000
INSTRUMENTS = ("marimba", "keys", "synth")


@dataclass(frozen=True)
class Hit:
    time: float  # absolute seconds
    midi: int


@dataclass(frozen=True)
class Section:
    name: str
    start: float
    duration: float
    hits: list[Hit]
    instrument: str
    chords: list[list[int]]


@dataclass(frozen=True)
class Score:
    title: str
    duration: float
    sections: list[Section]
    bpm: float
    beats_per_bar: int
    arrangement: str = "pop"


def _label(obj, key):
    if not isinstance(obj, dict) or not isinstance(obj.get(key), str) or not obj[key].strip():
        raise ValueError(f"Expected nonempty {key}")
    return obj[key].strip()


def _rows(obj, key, width=None):
    rows = obj.get(key)
    if not isinstance(rows, list) or not rows:
        raise ValueError(f"Expected nonempty {key} list")
    if width and any(not isinstance(row, list) or len(row) != width for row in rows):
        raise ValueError(f"{key} must have {width} values per row")
    return rows


def _note(value):
    if type(value) is not int or not 0 <= value <= 127:
        raise ValueError(f"Invalid MIDI note {value!r}")
    return value


def load(path):
    data = json.loads(Path(path).read_text(encoding="utf-8-sig"))
    title = _label(data, "title")
    bpm, meter = data.get("bpm"), data.get("beats_per_bar")
    if type(bpm) not in (int, float) or not 30 <= bpm <= 300:
        raise ValueError("Expected 30–300 bpm")
    if type(meter) is not int or not 2 <= meter <= 12:
        raise ValueError("Expected 2–12 beats_per_bar")
    seconds = 60 / bpm
    cursor = 0
    sections = []
    for row in _rows(data, "sections"):
        name = _label(row, "name")
        instrument = _label(row, "instrument")
        if instrument not in INSTRUMENTS:
            raise ValueError(f"Choose an instrument from {INSTRUMENTS}")
        chords = [[_note(n) for n in chord] for chord in _rows(row, "chords", 4)]
        beats = len(chords) * meter / 2
        hits = []
        previous = -1
        for beat, note in _rows(row, "hits", 2):
            if type(beat) not in (int, float) or not (0 <= beat < beats and beat > previous):
                raise ValueError(f"{name} needs increasing hit beats in [0, {beats})")
            hits.append(Hit((cursor + beat) * seconds, _note(note)))
            previous = beat
        sections.append(Section(name, cursor * seconds, beats * seconds, hits, instrument, chords))
        cursor += beats
    arrangement = data.get("arrangement", "pop")
    if arrangement not in ("pop", "chamber"):
        raise ValueError("Choose pop or chamber")
    return Score(title, cursor * seconds, sections, bpm, meter, arrangement)


def _time(length):
    return np.arange(round(length * RATE)) / RATE


def _phase(t, midi):
    return math.tau * 440 * 2 ** ((midi - 69) / 12) * t


def _lead(t, note, instrument, sustain):
    p = _phase(t, note)
    decay = t * (0.56 if sustain else 1)
    if instrument == "marimba":
        # A tuned bar's upper modes ring much less than its fundamental.
        bar = np.sin(p) * np.exp(-8 * decay)
        bar += 0.48 * np.sin(4 * p) * np.exp(-25 * t)
        bar += 0.22 * np.sin(9.7 * p) * np.exp(-65 * t)
        return bar
    if instrument == "keys":
        tine = 1.42 * np.exp(-10 * t) * np.sin(2.005 * p)
        return (0.74 * np.sin(p + tine) + 0.26 * np.sin(1.005 * p)) * np.exp(-4.2 * decay)
    # Detuned oscillators with rapidly decaying upper partials.
    synth = np.sin(p) + 0.36 * (np.sin(0.994 * p) + np.sin(1.006 * p))
    for harmonic in range(2, 9):
        synth += np.sin(harmonic * p) * np.exp(-harmonic * t) / harmonic
    return 0.61 * synth * np.exp(-6 * decay)


def _add(track, start, wave, level, pan=0):
    offset = round(start * RATE)
    dest = track[offset : offset + len(wave)]
    # Smooth the leading edge and release, including tails cut by the next section.
    n = len(dest)
    fade = min(round(0.008 * RATE), n)
    x = wave[:n] * level
    x[: min(48, n)] *= np.linspace(0, 1, min(48, n))
    x[n - fade :] *= np.linspace(1, 0, fade)
    dest[:, 0] += x * math.sqrt(1 - pan)
    dest[:, 1] += x * math.sqrt(1 + pan)


def _arrange(track, section, beat, half_bar):
    rng = np.random.default_rng(42)
    t = _time(0.8)
    for i, hit in enumerate(section.hits):
        when = hit.time - section.start
        pan = 0.16 * (-1) ** i
        length = section.hits[i + 1].time - hit.time if i + 1 < len(section.hits) else 0.7
        lead = _lead(t, hit.midi, section.instrument, i == len(section.hits) - 1)
        lead *= np.exp(-35 * np.maximum(0, t - length))
        click = (np.sin(math.tau * 1720 * t) + rng.standard_normal(len(t))) * np.exp(-250 * t)
        _add(track, when, lead + 0.13 * click, 0.43 if length < 0.35 else 0.49, pan)

    # Small early reflections and one dotted-eighth echo on the melody alone.
    direct = track.copy()
    for delay, gain in [(0.029, 0.12), (0.047, 0.09), (beat * 0.75, 0.13)]:
        samples = round(delay * RATE)
        track[samples:] += gain * direct[:-samples, ::-1]
    for channel, delay in enumerate((0.067, 0.089)):
        # A soft, diffuse stereo tail underneath the sharp contact sounds.
        n = round(delay * RATE)
        for i in range(n, len(track), n):
            tap = track[i : i + n, channel]
            tap += 0.17 * track[i - n : i - n + len(tap), channel]

    for i, (bass, *voices) in enumerate(section.chords):
        start = i * half_bar
        t = _time(half_bar)
        phase = _phase(t, bass)
        low = np.sin(phase) + 0.32 * np.sin(2 * phase) + 0.22 * np.sin(3 * phase)
        _add(track, start, low * np.exp(-3.2 * t), 0.29)
        if section.instrument != "keys" and i < len(section.chords) - 1:
            end = len(t) // 4
            _add(track, start + 0.75 * half_bar, low[:end] * np.exp(-7 * t[:end]), 0.17)
        for note, pan in zip(voices, [-0.62, 0.48, 0.22], strict=True):
            phase = _phase(t, note)
            chord = np.sin(phase) + 0.4 * np.sin(1.005 * phase) + 0.2 * np.sin(2 * phase)
            _add(track, start, chord * (1 - np.exp(-60 * t)) * np.exp(-2.2 * t), 0.075, pan)

    # A pitch sweep for the kick, a brushed backbeat and short offbeat hats.
    t = _time(0.29)
    kick = np.sin(math.tau * (52 * t + 3.2 * (1 - np.exp(-45 * t)))) * np.exp(-16 * t)
    for i in range(math.ceil(section.duration / beat - 1e-8)):
        when = i * beat
        noise = rng.standard_normal(len(t))
        if i % 2:
            rim = (np.sin(math.tau * 193 * t) + noise * 0.6) * np.exp(-27 * t)
            _add(track, when, rim, 0.135, -0.15)
        if i % 2 == 0 or section.instrument == "synth":
            _add(track, when, kick, 0.34)
        if i % 4 == 1 and section.instrument != "synth":
            _add(track, when + beat * 0.5, kick, 0.23)
        hat = np.diff(noise, prepend=0) * np.exp(-58 * t)
        _add(track, when + beat * 0.5, hat, 0.032, 0.4)
        if i % 4 == 3:
            _add(track, when + beat * 0.75, hat, 0.018, -0.4)


def _chamber(track, score):
    """Struck, slightly detuned piano strings and a quiet broken-chord accompaniment."""
    rng = np.random.default_rng(116)
    beat = 60 / score.bpm
    for section in score.sections:
        for i, hit in enumerate(section.hits):
            t = _time(1.7)
            p = _phase(t, hit.midi)
            string = np.zeros_like(t)
            for h, amp in enumerate((1, 0.53, 0.28, 0.14, 0.09, 0.04, 0.025, 0.02), 1):
                q = h * p * math.sqrt(1 + 0.00013 * h * h)
                string += amp * (np.sin(q) + 0.46 * np.sin(1.0014 * q)) * np.exp(-(2.85 + 0.9 * h) * t)
            if section.instrument != "keys":
                string += 0.38 * _lead(t, hit.midi, section.instrument, False)
            string += 0.19 * rng.standard_normal(len(t)) * np.exp(-220 * t)
            _add(track, hit.time, string, 0.25 if i % 3 else 0.29, (hit.midi - 72) * 0.021)
        half = beat * score.beats_per_bar / 2
        for i, chord in enumerate(section.chords):
            t = _time(1.4)
            for j, note in enumerate(chord):
                p = _phase(t, note)
                sound = np.sin(p) + 0.44 * np.sin(2.001 * p) + 0.24 * np.sin(3.003 * p)
                _add(
                    track,
                    section.start + (i + j * 0.19) * half,
                    sound * np.exp(-3.2 * t),
                    0.155 if j == 0 else 0.058,
                    -0.32 + 0.13 * j,
                )
    dry = track.copy()
    for dt in (0.025, 0.047, 0.079, 0.11, 0.143, 0.208, 0.28, 0.368, 0.45):
        delay = round(dt * RATE)
        track[delay:] += 0.11 * math.exp(-3.5 * dt) * dry[:-delay, ::-1]
    n = min(len(track), round(0.23 * RATE))
    track[-n:] *= np.linspace(1, 0, n)[:, None]


def synthesize(score):
    """Return a deterministic (samples, 2) float32 mix at 48 kHz."""
    track = np.zeros((round(score.duration * RATE), 2), dtype=np.float32)
    beat = 60 / score.bpm
    if score.arrangement == "chamber":
        _chamber(track, score)
    for section in score.sections if score.arrangement == "pop" else ():
        start = round(section.start * RATE)
        end = round((section.start + section.duration) * RATE)
        part = track[start:end]
        _arrange(part, section, beat, score.beats_per_bar * beat / 2)
        n = min(len(part), round(RATE * 0.09))
        part[-n:] *= np.linspace(1, 0, n)[:, None]
    np.tanh(track * 1.45, out=track)
    track *= 0.84 / max(float(np.max(np.abs(track))), 1e-6)
    return track
