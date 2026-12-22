"""Measure local reference audio. Only aggregate values belong in public source records."""

import argparse
import json
from pathlib import Path
from statistics import median

RATE = 16000


def summarize(seconds, spans, words):
    voiced = sum(stop - start for start, stop in spans)
    gaps = [b[0] - a[1] for a, b in zip(spans, spans[1:]) if b[0] - a[1] >= 0.16]
    return dict(
        seconds=round(seconds, 3),
        speech_share=round(voiced / seconds, 3),
        first_speech=round(spans[0][0], 3) if spans else None,
        pauses=len(gaps),
        median_pause=round(median(gaps), 3) if gaps else None,
        words=len(words),
        wps=round(len(words) / seconds, 2) if words else None,
    )


def measure(path, model, music):
    from faster_whisper.audio import decode_audio
    from faster_whisper.vad import VadOptions, get_speech_timestamps

    audio = decode_audio(str(path), sampling_rate=RATE)
    periods = get_speech_timestamps(
        audio, VadOptions(min_speech_duration_ms=160, min_silence_duration_ms=160, speech_pad_ms=0)
    )
    spans = [(s["start"] / RATE, s["end"] / RATE) for s in periods]
    words = []
    language = None
    if not music and spans:
        segments, info = model.transcribe(
            audio, beam_size=1, temperature=0, word_timestamps=True, condition_on_previous_text=False
        )
        language = info.language
        for segment in segments:
            for word in segment.words or []:
                if any(c.isalnum() for c in word.word):
                    words.append([word.start, word.end, word.word.strip()])
    return dict(
        summary=summarize(len(audio) / RATE, spans, words), language=language, spans=spans, words=words
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folders", type=Path, nargs="+")
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--model", default="base")
    parser.add_argument("--device", choices=("cpu", "cuda"), default="cpu")
    parser.add_argument("--music", action="store_true", help="Measure speech activity only, skip ASR")
    args = parser.parse_args()
    args.out.mkdir(exist_ok=True, parents=True)
    model = None
    if not args.music:
        from faster_whisper import WhisperModel

        model = WhisperModel(
            args.model, device=args.device, compute_type="int8" if args.device == "cpu" else "float16"
        )
    for folder in args.folders:
        for path in sorted(folder.iterdir()):
            if path.suffix.lower() not in {".mp4", ".webm", ".mp3", ".wav", ".m4a", ".mkv", ".mov", ".ogg"}:
                continue
            target = args.out / (path.name + ".voice.json")
            if target.exists():
                continue
            result = measure(path, model, args.music)
            result.update(model=None if args.music else args.model, media=path.name)
            with target.open("x", encoding="utf-8") as file:
                json.dump(result, file, ensure_ascii=False)
            print(path.name, result["language"], result["summary"], flush=True)


if __name__ == "__main__":
    main()
