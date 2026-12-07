from datetime import UTC, datetime, timedelta

from sweepstakes import db


def test_sample_data_has_four_contests(conn):
    contests = db.list_contests(conn)

    assert [c["title"] for c in contests] == [
        "Taylor Swift Ticket Drop",
        "Fill Up Fridays",
        "Jazz Fest VIP Weekend",
        "Holiday Shopping Spree",
    ]
    assert [db.status(c) for c in contests] == ["open", "open", "ended", "upcoming"]


def test_status_follows_the_contest_dates(conn):
    contest = db.get_contest(conn, 1)
    starts_at = datetime.fromisoformat(contest["starts_at"])
    ends_at = datetime.fromisoformat(contest["ends_at"])

    assert db.status(contest, now=starts_at - timedelta(seconds=1)) == "upcoming"
    assert db.status(contest, now=starts_at) == "open"
    assert db.status(contest, now=ends_at) == "ended"


def test_reset_can_load_many_entries(conn):
    db.reset(conn, entries=500)

    assert len(db.list_entries(conn, 1)) == 500


def test_unknown_contest_is_none(conn):
    assert db.get_contest(conn, 999) is None
