from sweepstakes import db, judge


def test_judge_entry_returns_the_models_score_and_reason(llm):
    score, reason = judge.judge_entry(
        llm,
        question="Which jazz record changed your life?",
        answer="Kind of Blue. My father played it every Sunday while he made pancakes.",
        name="Lena Fischer",
        email="lena@example.com",
    )

    assert 1 <= score <= 10
    assert reason
    assert "Which jazz record changed your life?" in llm.calls[0]["system"]


def test_judge_contest_scores_every_entry(conn, llm):
    judged = judge.judge_contest(conn, llm, contest_id=2)

    entries = db.list_entries(conn, 2)
    assert judged == len(entries) == 8
    assert all(1 <= entry["score"] <= 10 for entry in entries)
    assert len(llm.calls) == 8
