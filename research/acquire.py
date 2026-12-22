"""Collect public YouTube/TikTok research material, keeping only selected metadata."""

import argparse
from collections import Counter
from datetime import datetime, timezone
from hashlib import sha256
import json
from pathlib import Path
import re
import time
from urllib.parse import parse_qs, urlsplit


BASE = {
    "quiet": True,
    "noprogress": True,
    "geo_bypass": False,
    "socket_timeout": 25,
    "retries": 2,
    "extractor_retries": 2,
    "fragment_retries": 2,
}
FIELDS = (
    "title",
    "channel",
    "uploader",
    "upload_date",
    "duration",
    "view_count",
    "like_count",
    "comment_count",
    "repost_count",
    "width",
    "height",
    "fps",
    "language",
)


def now():
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def reason(error):
    # Downloader errors can include temporary media links.
    return re.sub(r"https?://\S+", "[URL]", str(error))[:500]


def write_json(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    temp = path.with_suffix(".tmp")
    temp.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf8")
    temp.replace(path)


def canonical(url):
    """Use only individual videos. Strip tracking, playlist and share parameters."""
    parts = urlsplit(url)
    host = parts.netloc.lower()
    path = parts.path.rstrip("/")
    if parts.scheme in ("https", "http"):
        if host in {"www.tiktok.com", "tiktok.com", "m.tiktok.com"}:
            match = re.fullmatch(r"/@[A-Za-z0-9._-]+/video/(\d{10,25})", path)
            if match:
                return "tiktok", match[1], f"https://www.tiktok.com{path}"
        video_id = ""
        if host in {"www.youtube.com", "youtube.com", "m.youtube.com"}:
            if path == "/watch":
                video_id = parse_qs(parts.query).get("v", [""])[0]
            elif path.startswith(("/shorts/", "/embed/")):
                video_id = path.split("/", 2)[2]
        elif host == "youtu.be":
            video_id = path[1:]
        if re.fullmatch(r"[a-zA-Z0-9_-]{11}", video_id):
            return "youtube", video_id, f"https://www.youtube.com/watch?v={video_id}"
    raise ValueError("Expected a YouTube video or a full TikTok /@name/video/ID URL")


def search(args, query, factory):
    key = sha256(f"{args.limit}:{query}".encode()).hexdigest()[:20]
    cache = args.folder / "searches" / (key + ".json")
    if cache.exists() and not args.refresh:
        return json.loads(cache.read_text("utf8"))["urls"]
    with factory(dict(BASE, extract_flat="in_playlist")) as client:
        data = client.extract_info(f"ytsearch{args.limit}:{query}", download=False)
        urls = [
            "https://www.youtube.com/watch?v=" + entry["id"]
            for entry in data["entries"]
            if entry and re.fullmatch(r"[a-zA-Z0-9_-]{11}", entry.get("id") or "")
        ]
    if not urls:
        raise ValueError("No YouTube results")
    write_json(cache, dict(query=query, observed_at=now(), urls=urls))
    return urls


def check(info, maximum):
    if not info or info.get("_type", "video") != "video":
        return "Video unavailable"
    if info.get("availability") not in (None, "public"):
        return "Video is not public"
    if info.get("is_live") or info.get("live_status") in ("is_live", "is_upcoming"):
        return "Live or upcoming video"
    if maximum and (not info.get("duration") or info["duration"] > maximum):
        return "Duration exceeds filter or is unknown"


def media_file(folder, stem):
    return next(
        (
            p.name
            for p in folder.glob(stem + ".*")
            if p.stem == stem and p.suffix in {".mp4", ".mkv", ".webm", ".mov"} and p.stat().st_size
        ),
        None,
    )


def fetch(args, platform, video_id, url, factory):
    folder = args.folder / platform / video_id
    meta = folder / (video_id + ".info.json")
    media = media_file(folder, video_id)
    languages = args.subs
    comments = args.comments if platform == "youtube" else 0
    if meta.exists() and not args.refresh:
        old = json.loads(meta.read_text("utf8"))
        reject = check(old, args.max_seconds)
        if reject:
            return dict(status="filtered", reason=reject)
        cached = old.get("requested", {})
        if (
            (media or not args.video)
            and (not cached.get("comments") or "sample_size" in old)
            and cached.get("comments", 0) >= comments
            and set(languages) <= set(cached.get("subs", []))
            and all(
                (folder / f"{video_id}.{lang}.vtt").exists() for lang in old.get("subtitle_languages", [])
            )
        ):
            gaps = ["subtitles:" + lang for lang in languages if lang not in old["subtitle_languages"]]
            if args.comments and not old.get("comments"):
                gaps.append("comments")
            return dict(status="cached", observed_at=old["observed_at"], gaps=gaps)

    total_comments = None

    def select(info, *, incomplete):
        nonlocal total_comments
        # yt-dlp's delayed comment extractor replaces comment_count with the
        # number of fetched rows. Capture the page's total before that step.
        if incomplete and "comments" not in info and str(info.get("id")) == video_id:
            total_comments = info.get("comment_count")
        if not incomplete:
            return check(info, args.max_seconds)

    opts = dict(
        BASE,
        noplaylist=True,
        match_filter=select,
        skip_download=bool(media) or not args.video,
        paths={"home": str(folder.resolve())},
        outtmpl=video_id + ".%(ext)s",
        overwrites=False,
        continuedl=True,
        format="bv*+ba/b",
        merge_output_format="mp4/mkv",
    )
    if comments:
        opts.update(
            getcomments=True,
            extractor_args={
                "youtube": {
                    "comment_sort": ["top"],
                    "max_comments": [str(comments), str(comments), "0", "0", "1"],
                }
            },
        )
    if languages:
        opts.update(
            writesubtitles=True,
            writeautomaticsub=True,
            subtitleslangs=languages,
            subtitlesformat="vtt/best",
            postprocessors=[dict(key="FFmpegSubtitlesConvertor", format="vtt", when="before_dl")],
        )
    with factory(opts) as client:
        info = client.extract_info(url, download=True)
    reject = check(info, args.max_seconds)
    if reject:
        return dict(status="filtered", reason=reject)
    if str(info["id"]) != video_id:
        raise ValueError("Unexpected video ID")

    # Avoid storing the full extractor response, temporary media URLs or comment author profiles.
    rows = [
        {"text": c["text"], "like_count": c.get("like_count")}
        for c in info.get("comments") or []
        if c.get("text")
    ][:comments]
    available = [lang for lang in languages if (folder / f"{video_id}.{lang}.vtt").is_file()]
    gaps = ["subtitles:" + lang for lang in languages if lang not in available]
    if args.comments and not rows:
        gaps.append("comments")
    media = media_file(folder, video_id)
    if args.video and not media:
        raise ValueError("No completed media file")
    observed = now()
    data = {field: info.get(field) for field in FIELDS}
    data.update(
        id=video_id,
        extractor_key=platform,
        webpage_url=url,
        observed_at=observed,
        comments=rows,
        comment_count=total_comments if comments else info.get("comment_count"),
        sample_size=len(rows),
        requested=dict(comments=comments, subs=languages),
        subtitle_languages=available,
        media=media,
        gaps=gaps,
    )
    write_json(meta, data)
    return dict(status="ok", observed_at=observed, gaps=gaps)


def acquire(args, factory):
    args.folder.mkdir(parents=True, exist_ok=True)
    log = args.folder / "acquisition.jsonl"
    seen = set()
    counts = Counter()

    def record(status, **extra):
        counts[status] += 1
        with log.open("a", encoding="utf8") as file:
            file.write(json.dumps(dict(at=now(), status=status, **extra), ensure_ascii=False) + "\n")

    def candidates():
        yield from args.url
        for path in args.urls:
            for line in path.read_text("utf-8-sig").splitlines():
                if line.strip() and not line.lstrip().startswith("#"):
                    yield line.strip()
        for query in args.search:
            try:
                yield from search(args, query, factory)
            except Exception as error:
                record("error", query=query, error=reason(error))

    for index, raw in enumerate(candidates(), 1):
        try:
            platform, video_id, url = canonical(raw)
        except ValueError as error:
            record("error", candidate=index, error=str(error))
            continue
        if (platform, video_id) in seen:
            continue
        seen.add((platform, video_id))
        try:
            result = fetch(args, platform, video_id, url, factory)
        except Exception as error:
            result = dict(status="error", error=reason(error))
        record(url=url, **result)
        print(f"{len(seen)}/{args.limit} {platform}:{video_id} {result['status']}", flush=True)
        if len(seen) >= args.limit:
            break
        if result["status"] != "cached":
            time.sleep(args.pause)
    return counts


def main(argv=None, factory=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    parser.add_argument(
        "--urls", type=Path, action="append", default=[], help="UTF-8 text file, one URL per line"
    )
    parser.add_argument("--url", action="append", default=[])
    parser.add_argument("--search", action="append", default=[], help="YouTube query")
    parser.add_argument("--limit", type=int, default=20, help="Unique candidate limit including cache hits")
    parser.add_argument("--comments", type=int, default=0, help="Maximum YouTube top-level comments per item")
    parser.add_argument("--subs", default="", help="Exact language codes, e.g. en,de")
    parser.add_argument("--video", action="store_true", help="Download video and audio")
    parser.add_argument("--max-seconds", type=int)
    parser.add_argument("--pause", type=float, default=2)
    parser.add_argument("--refresh", action="store_true", help="Refresh metadata and search results")
    args = parser.parse_args(argv)
    args.subs = args.subs.split(",") if args.subs else []
    if any(not re.fullmatch(r"[a-zA-Z0-9-]+", lang) for lang in args.subs):
        parser.error("Use --subs en,de or another comma-separated list of language codes")
    if not (args.url or args.urls or args.search) or any(not p.is_file() for p in args.urls):
        parser.error("Provide --url URL, --urls FILE or --search QUERY")
    if (
        args.limit < 1
        or args.comments < 0
        or args.pause < 0
        or (args.max_seconds is not None and args.max_seconds < 1)
    ):
        parser.error("Invalid limit, duration, comment count or pause")
    if factory is None:
        try:
            from yt_dlp import YoutubeDL as factory
        except ImportError:
            parser.error("Install yt-dlp with uv sync --locked --extra research")
    counts = acquire(args, factory)
    print(dict(counts))
    return 1 if counts["error"] or not (counts["ok"] + counts["cached"]) else 0


if __name__ == "__main__":
    raise SystemExit(main())
