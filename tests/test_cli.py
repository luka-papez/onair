from sweepstakes.cli import main


def test_contests_lists_every_contest(conn, capsys):
    assert main(["contests"]) == 0

    out = capsys.readouterr().out
    assert "Taylor Swift Ticket Drop" in out
    assert "Holiday Shopping Spree" in out


def test_entries_shows_scores(conn, capsys):
    assert main(["entries", "3"]) == 0

    out = capsys.readouterr().out
    assert "Lena Fischer" in out
    assert "Kind of Blue" in out
