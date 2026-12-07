import pytest

from sweepstakes import db
from sweepstakes.llm import FakeLLM


@pytest.fixture
def conn(tmp_path, monkeypatch):
    """A fresh database with the sample data, used by the code under test and the CLI."""
    path = tmp_path / "test.db"
    monkeypatch.setenv("SWEEPSTAKES_DB", str(path))
    connection = db.connect(path)
    yield connection
    connection.close()


@pytest.fixture
def llm():
    """A fast, well-behaved model: no latency, no rate limit, no errors. Override what you need."""
    return FakeLLM(latency=0, requests_per_second=1_000_000, error_rate=0, format_error_rate=0, seed=1)
