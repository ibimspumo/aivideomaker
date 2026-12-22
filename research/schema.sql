PRAGMA foreign_keys=ON;
CREATE TABLE IF NOT EXISTS sounds (
    id TEXT PRIMARY KEY, title TEXT NOT NULL, url TEXT NOT NULL UNIQUE,
    moment TEXT NOT NULL, cue TEXT NOT NULL, tags TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS videos (
    video TEXT PRIMARY KEY, url TEXT NOT NULL, title TEXT, creator TEXT,
    published TEXT, duration REAL CHECK(duration > 0),
    lufs REAL, peak REAL, source TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS concepts (
    concept TEXT, video TEXT REFERENCES videos, PRIMARY KEY(concept,video)
);
CREATE TABLE IF NOT EXISTS voice_profiles (
    video TEXT PRIMARY KEY REFERENCES videos, source TEXT NOT NULL, lang TEXT,
    seconds REAL NOT NULL CHECK(seconds > 0),
    speech_share REAL CHECK(speech_share BETWEEN 0 AND 1),
    first_speech REAL, pauses INTEGER, median_pause REAL, words INTEGER, wps REAL,
    direction TEXT
);
CREATE TABLE IF NOT EXISTS metrics (
    video TEXT REFERENCES videos, at TEXT NOT NULL, source TEXT NOT NULL,
    views INTEGER CHECK(views >= 0), likes INTEGER CHECK(likes >= 0),
    comment_count INTEGER CHECK(comment_count >= 0), PRIMARY KEY(video,at)
);
CREATE TABLE IF NOT EXISTS events (
    video TEXT REFERENCES videos, kind TEXT, start REAL CHECK(start >= 0),
    end REAL CHECK(end > start), text TEXT NOT NULL, value REAL, source TEXT NOT NULL,
    PRIMARY KEY(video,kind,start,text)
);
CREATE TABLE IF NOT EXISTS transcripts (
    video TEXT REFERENCES videos, lang TEXT, source TEXT, start REAL CHECK(start >= 0),
    end REAL CHECK(end > start), text TEXT NOT NULL, PRIMARY KEY(video,lang,source,start)
);
CREATE TABLE IF NOT EXISTS comments (
    video TEXT REFERENCES videos, at TEXT, rank INTEGER CHECK(rank > 0),
    text TEXT NOT NULL, likes INTEGER CHECK(likes >= 0), source TEXT NOT NULL,
    PRIMARY KEY(video,at,rank)
);
CREATE VIEW IF NOT EXISTS latest AS
SELECT v.*, m.at, m.views, m.likes, m.comment_count
FROM videos v LEFT JOIN metrics m ON v.video=m.video AND m.at=(
    SELECT max(at) FROM metrics WHERE video=v.video
);
CREATE VIEW IF NOT EXISTS evidence AS
SELECT video,kind,start,text,source FROM events
UNION ALL SELECT video,'transcript',start,text,source FROM transcripts
UNION ALL SELECT video,'comment',NULL,text,source FROM comments
UNION ALL SELECT video,'title',NULL,title,source FROM videos WHERE title IS NOT NULL;
