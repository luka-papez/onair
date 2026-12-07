"""Command line interface: python -m sweepstakes <command>."""

from __future__ import annotations

import argparse
import sys
import textwrap

from . import db, judge
from .llm import get_llm


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="python -m sweepstakes", description="Run radio contests.")
    commands = parser.add_subparsers(dest="command", required=True)

    reset = commands.add_parser("reset", help="wipe the database and load the sample data")
    reset.add_argument("--entries", type=int, default=30, help="entries in contest 1 (default: 30)")

    commands.add_parser("contests", help="list the contests")

    entries = commands.add_parser("entries", help="list a contest's entries and their scores")
    entries.add_argument("contest_id", type=int)

    judge_cmd = commands.add_parser("judge", help="score a contest's entries with the language model")
    judge_cmd.add_argument("contest_id", type=int)
    judge_cmd.add_argument("--prompt", default="v1", help="which prompts/judge_*.txt to use (default: v1)")

    args = parser.parse_args(argv)
    conn = db.connect()

    if args.command == "reset":
        db.reset(conn, entries=args.entries)
        print(f"Database reset with sample data ({args.entries} entries in contest 1).")

    elif args.command == "contests":
        print(f"{'ID':>3}  {'Contest':<26} {'Station':<16} {'Status':<9} {'Entries':>7} {'Judged':>7}")
        for contest in db.list_contests(conn):
            print(f"{contest['id']:>3}  {contest['title']:<26} {contest['station_name']:<16} "
                  f"{db.status(contest):<9} {contest['entry_count']:>7} {contest['judged_count']:>7}")

    elif args.command == "entries":
        contest = db.get_contest(conn, args.contest_id)
        print(f"{contest['title']}: {contest['question']}\n")
        for entry in db.list_entries(conn, args.contest_id):
            score = "-" if entry["score"] is None else entry["score"]
            print(f"#{entry['id']:<5} {entry['name']:<18} {score:>2}  {textwrap.shorten(entry['answer'], 70)}")

    elif args.command == "judge":
        judged = judge.judge_contest(conn, get_llm(), args.contest_id, args.prompt)
        print(f"Judged {judged} entries.")

    return 0


if __name__ == "__main__":
    sys.exit(main())
