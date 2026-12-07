"""The SQLite database: schema, sample data and the queries the app needs."""

from __future__ import annotations

import os
import random
import sqlite3
from datetime import UTC, datetime, timedelta
from pathlib import Path

from . import sample_data

DEFAULT_PATH = Path(__file__).resolve().parent.parent / "sweepstakes.db"

SCHEMA = """
CREATE TABLE stations (
    id INTEGER PRIMARY KEY,
    name TEXT NOT NULL,
    call_sign TEXT NOT NULL UNIQUE,
    city TEXT NOT NULL
);

CREATE TABLE contests (
    id INTEGER PRIMARY KEY,
    station_id INTEGER NOT NULL REFERENCES stations(id),
    title TEXT NOT NULL,
    prize TEXT NOT NULL,
    question TEXT NOT NULL,
    starts_at TEXT NOT NULL,
    ends_at TEXT NOT NULL
);

CREATE TABLE entries (
    id INTEGER PRIMARY KEY,
    contest_id INTEGER NOT NULL REFERENCES contests(id),
    name TEXT NOT NULL,
    email TEXT NOT NULL,
    phone TEXT NOT NULL,
    answer TEXT NOT NULL,
    created_at TEXT NOT NULL,
    score INTEGER,       -- 1 to 10, set by the judge; NULL until judged
    reason TEXT,         -- the judge's one-line explanation
    judged_at TEXT
);

CREATE INDEX entries_contest_id ON entries(contest_id);
"""


def connect(path: str | Path | None = None) -> sqlite3.Connection:
    """Open the database, creating it with sample data the first time."""
    path = Path(path or os.environ.get("SWEEPSTAKES_DB") or DEFAULT_PATH)
    is_new = not path.exists()
    conn = sqlite3.connect(path)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    if is_new:
        reset(conn)
    return conn


def reset(conn: sqlite3.Connection, *, entries: int = 30, seed: int = 42) -> None:
    """Drop everything and load the sample data, with `entries` entries in the first contest."""
    for table in ("entries", "contests", "stations"):
        conn.execute(f"DROP TABLE IF EXISTS {table}")
    conn.executescript(SCHEMA)
    rng = random.Random(seed)
    now = datetime.now(UTC).replace(microsecond=0)

    conn.executemany("INSERT INTO stations (id, name, call_sign, city) VALUES (?, ?, ?, ?)", sample_data.STATIONS)

    for contest in sample_data.CONTESTS:
        starts_at = now + timedelta(days=contest["starts_in_days"])
        ends_at = now + timedelta(days=contest["ends_in_days"])
        conn.execute(
            "INSERT INTO contests (id, station_id, title, prize, question, starts_at, ends_at)"
            " VALUES (?, ?, ?, ?, ?, ?, ?)",
            (contest["id"], contest["station_id"], contest["title"], contest["prize"], contest["question"],
             _iso(starts_at), _iso(ends_at)),
        )

        if contest["id"] == 1:
            answers = sample_data.generate_answers(rng, entries)
        else:
            answers = contest["answers"]

        span = min(now, ends_at) - starts_at
        for answer in answers:
            if isinstance(answer, str):
                answer = {"answer": answer}
            name = answer.get("name") or f"{rng.choice(sample_data.FIRST_NAMES)} {rng.choice(sample_data.LAST_NAMES)}"
            created_at = starts_at + span * answer.get("at", rng.random())
            judged_at = ends_at + timedelta(hours=2) if answer.get("judged") else None
            conn.execute(
                "INSERT INTO entries (contest_id, name, email, phone, answer, created_at, score, reason, judged_at)"
                " VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)",
                (contest["id"], name, _email(rng, name), _phone(rng), answer["answer"], _iso(created_at),
                 answer.get("score"), answer.get("reason"), judged_at and _iso(judged_at)),
            )
    conn.commit()


def get_contest(conn: sqlite3.Connection, contest_id: int) -> sqlite3.Row | None:
    return conn.execute(
        "SELECT contests.*, stations.name AS station_name FROM contests"
        " JOIN stations ON stations.id = contests.station_id WHERE contests.id = ?",
        (contest_id,),
    ).fetchone()


def list_contests(conn: sqlite3.Connection) -> list[sqlite3.Row]:
    return conn.execute(
        "SELECT contests.*, stations.name AS station_name,"
        " (SELECT COUNT(*) FROM entries WHERE entries.contest_id = contests.id) AS entry_count,"
        " (SELECT COUNT(*) FROM entries WHERE entries.contest_id = contests.id AND score IS NOT NULL) AS judged_count"
        " FROM contests JOIN stations ON stations.id = contests.station_id ORDER BY contests.id"
    ).fetchall()


def list_entries(conn: sqlite3.Connection, contest_id: int) -> list[sqlite3.Row]:
    return conn.execute("SELECT * FROM entries WHERE contest_id = ? ORDER BY id", (contest_id,)).fetchall()


def save_score(conn: sqlite3.Connection, entry_id: int, score: int, reason: str) -> None:
    conn.execute(
        "UPDATE entries SET score = ?, reason = ?, judged_at = ? WHERE id = ?",
        (score, reason, _iso(datetime.now(UTC)), entry_id),
    )


def status(contest: sqlite3.Row, now: datetime | None = None) -> str:
    """'upcoming', 'open' or 'ended'."""
    now = now or datetime.now(UTC)
    if now < datetime.fromisoformat(contest["starts_at"]):
        return "upcoming"
    if now >= datetime.fromisoformat(contest["ends_at"]):
        return "ended"
    return "open"


def _iso(moment: datetime) -> str:
    return moment.replace(microsecond=0).isoformat()


def _email(rng: random.Random, name: str) -> str:
    first, last = name.lower().split()[0], name.lower().split()[-1]
    return rng.choice([f"{first}.{last}", f"{first}{last[0]}", f"{first[0]}{last}"]) + "@" + rng.choice(
        ["gmail.com", "yahoo.com", "outlook.com", "icloud.com"]
    )


def _phone(rng: random.Random) -> str:
    return f"(801) 555-{rng.randint(0, 9999):04d}"
