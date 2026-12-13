"""Tests for the SQLite layer and the SQL query files."""

from pathlib import Path

from db import build_database, run_query_file
from generator import generate_calls, write_jsonl

QUERIES = Path(__file__).resolve().parents[1] / "queries"


def test_round_trip_count(tmp_path):
    """All generated calls must reach the database."""
    calls = generate_calls(50, seed=2)
    jsonl = write_jsonl(tmp_path / "calls.jsonl", calls)
    connection = build_database(jsonl, tmp_path / "calls.db")
    total = connection.execute("SELECT COUNT(*) FROM calls").fetchone()[0]
    assert total == 50
    connection.close()


def test_every_query_file_runs(tmp_path):
    """Each SQL file must run against a loaded database."""
    jsonl = write_jsonl(tmp_path / "calls.jsonl", generate_calls(30, seed=4))
    connection = build_database(jsonl, tmp_path / "calls.db")
    for sql_path in sorted(QUERIES.glob("*.sql")):
        rows = run_query_file(connection, sql_path)
        assert rows, f"{sql_path.name} returned no rows"
    connection.close()


def test_failure_counts_cover_all_labels(tmp_path):
    """The failure mode query must group every call exactly once."""
    calls = generate_calls(60, seed=6)
    jsonl = write_jsonl(tmp_path / "calls.jsonl", calls)
    connection = build_database(jsonl, tmp_path / "calls.db")
    rows = run_query_file(connection, QUERIES / "failure_mode_counts.sql")
    assert sum(row["calls"] for row in rows) == len(calls)
    connection.close()
