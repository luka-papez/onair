# 📻 Sweepstakes

Thanks for interviewing with us. This is the sample Python app you'll work in during your
interviews. This page explains what we expect from you and how to get the app running.

## What we expect from you

### Before your first interview

1. **Make your own copy of this repository.** Click **Use this template → Create a new repository**
   at the top of this page. Private is fine.
2. **Get the app running on your own computer**, with Python or Docker (see [Running the app](#running-the-app)).
   It's the setup you'd work in every day, and we'd like to see you in it. GitHub Codespaces is
   there as a fallback if neither works for you.
3. **Read [Task 0](TASKS.md)**, the task for your first interview, but **don't start it**:
   we'll do it together during the call.
4. **When the call starts**, have a terminal open in the project with `python -m sweepstakes contests`
   working, and be ready to share your screen.

A senior engineer should be up and running in 10 minutes or less. If you get stuck, see
[Getting stuck](#getting-stuck).

### During the interviews

- **Share your screen and think aloud.** We care about how you work, not only whether you finish.
- **Use your normal editor and any documentation you like** (docs.python.org, Stack Overflow, your model provider's docs).
- **AI assistants are allowed** (Copilot, ChatGPT, Claude, Cursor and similar). If you use them, we'll
  expect more: a finished, tested result, and that you can explain every line of it.
- **Ask if something is unclear.** Asking a good question is part of the job.
- **Follow the instructions closely.** A small change that does exactly what was asked beats a big one that doesn't.

### After the first interview

Keep your copy of the repository. If you move on to the next interview, you'll work in the same copy,
and we may ask you to add us as a collaborator so we can look at your changes.

## Running the app

The app needs only Python 3.11 or newer and pytest. There's no web server, no API key and no
external database: it uses SQLite and a simulated language model. Pick one option.

### Option A: uv

With [uv](https://docs.astral.sh/uv/):

```bash
uv run python -m sweepstakes contests
uv run pytest
```

### Option B: Python and pip

```bash
python3 -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements-dev.txt

python -m sweepstakes contests
pytest
```

### Option C: Docker

You need Docker with Compose v2. Prefix every command with `docker compose run --rm app`:

```bash
docker compose run --rm app python -m sweepstakes contests
docker compose run --rm app pytest
```

### Fallback: GitHub Codespaces

Only if none of the above works for you. On your copy's GitHub page, click
**Code → Codespaces → Create codespace on main**. You get VS Code in your browser with Python
already set up; run the commands from Option B (without the venv steps) in its terminal.

### Check that it works

- `python -m sweepstakes contests` shows a table of 4 contests.
- `pytest` ends with every test passing.

## Getting stuck

| Problem | Fix |
|---|---|
| `python` is Python 2 or not found | Use `python3`. Check `python3 --version` shows 3.11 or newer. |
| `No module named sweepstakes` | Run commands from the repository's root folder. |
| The data looks wrong or you want to start over | `python -m sweepstakes reset` recreates the sample data. |
| Something else | Reply to your interview email with what you tried and the exact error. |

## About the app

Radio and TV stations run contests. Each contest asks listeners a question ("Which jazz record
changed your life?"), listeners send in their answers, and a language model judges every answer
with a score from 1 to 10. Station staff use the scores to pick winners, and the DJs read the best
entries on air. It's small on purpose: you can read the whole thing in about 5 minutes.

```
sweepstakes/cli.py           The commands (python -m sweepstakes ...)
sweepstakes/judge.py         Scores entries with the language model
sweepstakes/llm.py           The (simulated) language model: slow, rate limited, imperfect
sweepstakes/db.py            SQLite schema and queries
sweepstakes/sample_data.py   Sample stations, contests and entries
prompts/                     Prompt templates for the judge
data/                        Other data
tests/                       pytest tests
```

The language model is simulated so you need no API key and everyone gets the same model. It
behaves like a hosted one: it's slow, it has a rate limit, and it isn't perfectly reliable. Treat
it as you would a real one.

### Commands

| Command | What it does |
|---|---|
| `python -m sweepstakes contests` | List the contests |
| `python -m sweepstakes entries 3` | List contest 3's entries and their scores |
| `python -m sweepstakes judge 2` | Score contest 2's entries with the language model |
| `python -m sweepstakes reset` | Wipe the database and recreate the sample data |
| `pytest` | Run the tests |

Set `LLM_LATENCY_MS` to change how long the model takes to answer (default 500) and `LLM_SEED`
to make its answers repeatable.
