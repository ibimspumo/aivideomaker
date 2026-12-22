"""Offline research library. Never export the private database into the seed corpus."""

import argparse
from contextlib import closing
from datetime import datetime, timezone
import json
from pathlib import Path
import sqlite3
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parent
DATABASE = ROOT / "projects" / "research.sqlite"
DEFAULT = "roblox-in-this-town"


def connect(path):
    path.parent.mkdir(exist_ok=True, parents=True)
    db = sqlite3.connect(path)
    db.row_factory = sqlite3.Row
    db.executescript((ROOT / "research/schema.sql").read_text("utf8"))
    return db


def utc(value):
    dt = datetime.fromisoformat(value.replace("Z", "+00:00"))
    if dt.tzinfo is None:
        raise ValueError("Include the observation time zone")
    return dt.astimezone(timezone.utc).isoformat(timespec="seconds")


def metadata(path, observed, top):
    """Reduce a local yt-dlp info file to the fields used for this study."""
    data = json.loads(path.read_text(encoding="utf-8-sig"))
    if data.get("_type", "video") != "video":
        raise ValueError(f"{path}: expected one video")
    date = data.get("upload_date")
    comments = sorted(
        (c for c in data.get("comments") or [] if c.get("text")),
        key=lambda c: c.get("like_count") or 0,
        reverse=True,
    )
    metric = dict(
        at=observed,
        views=data.get("view_count"),
        likes=data.get("like_count"),
        comment_count=data.get("comment_count"),
    )
    return dict(
        platform=data["extractor_key"],
        id=str(data["id"]),
        url=data["webpage_url"],
        title=data.get("title"),
        creator=data.get("channel") or data.get("uploader"),
        published=datetime.strptime(date, "%Y%m%d").date().isoformat() if date else None,
        duration=data.get("duration"),
        source="yt-dlp info.json",
        metrics=[metric] if any(v is not None for k, v in metric.items() if k != "at") else [],
        comments=[
            dict(at=observed, rank=i, text=c["text"], likes=c.get("like_count"))
            for i, c in enumerate(comments[:top], 1)
        ],
    )


def save(db, concept, item):
    key = item["platform"].lower() + ":" + item["id"]
    source = item["source"]
    url = item.get("url")
    if not isinstance(url, str) or not url or any(c.isspace() for c in url):
        raise ValueError(f"{key}: missing or invalid original video URL")
    parts = urlsplit(url)
    if parts.scheme not in ("http", "https") or not parts.hostname or parts.username is not None:
        raise ValueError(f"{key}: expected a public original video URL")
    db.execute(
        """INSERT INTO videos VALUES(?,?,?,?,?,?,?,?,?)
        ON CONFLICT(video) DO UPDATE SET
          url=CASE WHEN trim(videos.url)='' THEN excluded.url ELSE videos.url END,
          title=coalesce(excluded.title,title), creator=coalesce(excluded.creator,creator),
          published=coalesce(excluded.published,published), duration=coalesce(excluded.duration,duration),
          lufs=coalesce(excluded.lufs,lufs), peak=coalesce(excluded.peak,peak)""",
        (
            key,
            url,
            item.get("title"),
            item.get("creator"),
            item.get("published"),
            item.get("duration"),
            item.get("lufs"),
            item.get("peak"),
            source,
        ),
    )
    db.execute("INSERT OR IGNORE INTO concepts VALUES(?,?)", (concept, key))
    if "voice" in item:
        profile = item["voice"]
        db.execute(
            """INSERT OR REPLACE INTO voice_profiles VALUES(?,?,?,?,?,?,?,?,?,?,?)""",
            (
                key,
                profile["source"],
                profile.get("lang"),
                profile["seconds"],
                profile.get("speech_share"),
                profile.get("first_speech"),
                profile.get("pauses"),
                profile.get("median_pause"),
                profile.get("words"),
                profile.get("wps"),
                profile.get("direction"),
            ),
        )
    for m in item.get("metrics", []):
        db.execute(
            """INSERT INTO metrics VALUES(?,?,?,?,?,?)
            ON CONFLICT(video,at) DO UPDATE SET views=coalesce(excluded.views,views),
            likes=coalesce(excluded.likes,likes),comment_count=coalesce(excluded.comment_count,comment_count)""",
            (
                key,
                utc(m["at"]),
                m.get("source", source),
                m.get("views"),
                m.get("likes"),
                m.get("comment_count"),
            ),
        )
    for e in item.get("events", []):
        db.execute(
            "INSERT OR REPLACE INTO events VALUES(?,?,?,?,?,?,?)",
            (key, e["kind"], e["start"], e.get("end"), e["text"], e.get("value"), e.get("source", source)),
        )
    for t in item.get("transcripts", []):
        db.execute(
            "DELETE FROM transcripts WHERE video=? AND lang=? AND source=?", (key, t["lang"], t["source"])
        )
        db.executemany(
            "INSERT INTO transcripts VALUES(?,?,?,?,?,?)",
            [(key, t["lang"], t["source"], s["start"], s["end"], s["text"]) for s in t["segments"]],
        )
    for at in {utc(c["at"]) for c in item.get("comments", [])}:
        db.execute("DELETE FROM comments WHERE video=? AND at=?", (key, at))
    for c in item.get("comments", []):
        db.execute(
            "INSERT OR REPLACE INTO comments VALUES(?,?,?,?,?,?)",
            (key, utc(c["at"]), c["rank"], c["text"], c.get("likes"), c.get("source", source)),
        )


def load_file(db, concept, path):
    with path.open(encoding="utf-8-sig") as file:
        for i, line in enumerate(file, 1):
            if line.strip():
                try:
                    save(db, concept, json.loads(line))
                except (KeyError, ValueError, TypeError, sqlite3.Error) as error:
                    raise ValueError(f"{path}:{i}: {error}") from error


def seed(db):
    for path in sorted((ROOT / "formats").glob("*/research/*.jsonl")):
        load_file(db, path.parents[1].name, path)
    load_file(db, "rendering", ROOT / "research/rendering.jsonl")
    seed_sounds(db)


def seed_sounds(db):
    with (ROOT / "research/sounds.jsonl").open(encoding="utf-8-sig") as file:
        for line in file:
            row = json.loads(line)
            row["tags"] = " ".join(row["tags"])
            db.execute(
                """INSERT INTO sounds VALUES(:id,:title,:url,:moment,:cue,:tags)
                ON CONFLICT(id) DO UPDATE SET title=excluded.title,url=excluded.url,
                moment=excluded.moment,cue=excluded.cue,tags=excluded.tags""",
                row,
            )


def sounds(db, term="", limit=100):
    if not db.execute("SELECT 1 FROM sounds LIMIT 1").fetchone():
        seed_sounds(db)
    return db.execute(
        """SELECT id,title,moment,cue,url FROM sounds
        WHERE instr(lower(id||' '||title||' '||moment||' '||cue||' '||tags),lower(?))>0
        ORDER BY id=? DESC, moment=? DESC, id LIMIT ?""",
        (term, term, term, limit),
    )


def original_urls(db, concept):
    rows = db.execute(
        """SELECT DISTINCT url FROM videos JOIN concepts USING(video)
        WHERE concept=? ORDER BY url""",
        (concept,),
    )
    return [row["url"] for row in rows]


def find(db, concept, term, limit):
    return db.execute(
        """SELECT video,url,kind,start,text,e.source FROM evidence e
        JOIN concepts USING(video) JOIN videos USING(video)
        WHERE concept=? AND (instr(lower(text),lower(?))>0 OR kind=lower(?))
        ORDER BY video,start LIMIT ?""",
        (concept, term, term, limit),
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--db", type=Path, default=DATABASE)
    parser.add_argument("--concept", default=DEFAULT)
    sub = parser.add_subparsers(dest="action", required=True)
    sub.add_parser("init")
    sub.add_parser("concepts", help="Count original sources and observations by format")
    sub.add_parser("voices", help="Local speech measurements and listening notes")
    sub.add_parser("list")
    sound = sub.add_parser("sounds", help="Find a sound by cue, moment, tag or ID")
    sound.add_argument("term", nargs="?", default="")
    sound.add_argument("--limit", type=int, default=100)
    urls = sub.add_parser("urls", help="Export original video links for another study")
    urls.add_argument("-o", "--output", type=Path)
    search = sub.add_parser("find")
    search.add_argument("term")
    search.add_argument("--limit", type=int, default=12)
    sub.add_parser("import").add_argument("files", type=Path, nargs="+")
    batch = sub.add_parser("info")
    batch.add_argument("folder", type=Path)
    batch.add_argument("--at", required=True, help="UTC observation timestamp for this batch")
    batch.add_argument("--top", type=int, default=5)
    args = parser.parse_args()
    with closing(connect(args.db)) as db, db:
        if args.action == "init" or not db.execute("SELECT 1 FROM videos LIMIT 1").fetchone():
            seed(db)
        if args.action == "init":
            print(args.db, db.execute("SELECT count(*) FROM videos").fetchone()[0], "videos")
            return
        if args.action == "urls":
            links = original_urls(db, args.concept)
            if not links:
                parser.error(f"No sources for {args.concept!r}")
            if args.output:
                args.output.parent.mkdir(exist_ok=True, parents=True)
                try:
                    with args.output.open("x", encoding="utf-8") as file:
                        print(*links, sep="\n", file=file)
                except FileExistsError:
                    parser.error(f"{args.output} already exists. Choose a new name.")
            else:
                print(*links, sep="\n")
            return
        if args.action == "info":
            files = sorted(args.folder.rglob("*.info.json"))
            if not files or args.top < 0:
                parser.error("Provide a directory of *.info.json files and a nonnegative --top")
            for path in files:
                save(db, args.concept, metadata(path, utc(args.at), args.top))
        if args.action == "import":
            for path in args.files:
                load_file(db, args.concept, path)
        if args.action == "concepts":
            rows = db.execute(
                """SELECT concept, count(DISTINCT video) AS videos, count(e.kind) AS observations
                FROM concepts LEFT JOIN events e USING(video) GROUP BY concept ORDER BY concept"""
            )
        elif args.action == "voices":
            rows = db.execute(
                """SELECT p.*,v.url FROM voice_profiles p JOIN videos v USING(video)
                JOIN concepts USING(video) WHERE concept=? ORDER BY direction IS NULL,video""",
                (args.concept,),
            )
        elif args.action == "sounds":
            rows = sounds(db, args.term, args.limit)
        elif args.action == "find":
            rows = find(db, args.concept, args.term, args.limit)
        else:
            rows = db.execute(
                """SELECT video,url,title,duration,views,at,
              (SELECT count(*) FROM events e WHERE e.video=l.video AND kind='shot') shots,
              (SELECT count(*) FROM transcripts t WHERE t.video=l.video) segments
              FROM latest l JOIN concepts USING(video) WHERE concept=? ORDER BY views DESC""",
                (args.concept,),
            )
            if args.action != "list":
                print(args.db, len(rows.fetchall()), "videos")
                return
        for row in rows:
            print(json.dumps(dict(row), ensure_ascii=False))


if __name__ == "__main__":
    main()
