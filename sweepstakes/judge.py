"""Scores contest entries with the language model."""

from __future__ import annotations

import json
import sqlite3
from pathlib import Path

from . import db
from .llm import FakeLLM

PROMPTS = Path(__file__).resolve().parent.parent / "prompts"


def judge_entry(llm: FakeLLM, question: str, answer: str, name: str, email: str,
                prompt: str = "v1") -> tuple[int, str]:
    """Ask the model to score one answer. Returns (score, reason)."""
    system = (PROMPTS / f"judge_{prompt}.txt").read_text().format(question=question)
    user = f"Entry from {name} <{email}>:\n\n{answer}"

    completion = llm.complete(system=system, user=user, temperature=0.7, max_tokens=64)
    result = json.loads(completion.text)
    return int(result["score"]), result["reason"]


def judge_contest(conn: sqlite3.Connection, llm: FakeLLM, contest_id: int, prompt: str = "v1") -> int:
    """Score every entry in a contest. Returns how many entries were judged."""
    contest = db.get_contest(conn, contest_id)
    entries = db.list_entries(conn, contest_id)
    for number, entry in enumerate(entries, start=1):
        print(f"Judging entry {number}/{len(entries)}...", flush=True)
        score, reason = judge_entry(llm, contest["question"], entry["answer"], entry["name"], entry["email"], prompt)
        db.save_score(conn, entry["id"], score, reason)
    conn.commit()
    return len(entries)
