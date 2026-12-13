"""Store voice-call records in SQLite and run the SQL files in queries/.

Usage:
    python src/db.py --jsonl data/calls.jsonl --db data/calls.db
"""

from __future__ import annotations

import argparse
import json
import sqlite3
from pathlib import Path

SCHEMA = """
CREATE TABLE IF NOT EXISTS calls (
    call_id TEXT PRIMARY KEY,
    started_at TEXT NOT NULL,
    duration_sec REAL NOT NULL,
    asr_confidence REAL NOT NULL,
    asr_latency_ms REAL NOT NULL,
    asr_word_count INTEGER NOT NULL,
    transcript TEXT NOT NULL,
    llm_intent TEXT NOT NULL,
    llm_intent_confidence REAL NOT NULL,
    llm_latency_ms REAL NOT NULL,
    tts_latency_ms REAL NOT NULL,
    dropout_ratio REAL NOT NULL,
    snr_db REAL NOT NULL,
    outcome TEXT NOT NULL,
    failure_mode TEXT NOT NULL
);
"""

INSERT_SQL = """
INSERT OR REPLACE INTO calls VALUES (
    :call_id, :started_at, :duration_sec, :asr_confidence, :asr_latency_ms,
    :asr_word_count, :transcript, :llm_intent, :llm_intent_confidence,
    :llm_latency_ms, :tts_latency_ms, :dropout_ratio, :snr_db, :outcome,
    :failure_mode
);
"""

COLUMNS = (
    "call_id",
    "started_at",
    "duration_sec",
    "asr_confidence",
    "asr_latency_ms",
    "asr_word_count",
    "transcript",
    "llm_intent",
    "llm_intent_confidence",
    "llm_latency_ms",
    "tts_latency_ms",
    "dropout_ratio",
    "snr_db",
    "outcome",
    "failure_mode",
)


def connect(db_path: Path | str) -> sqlite3.Connection:
    """Open a SQLite connection with row access by column name."""
    connection = sqlite3.connect(str(db_path))
    connection.row_factory = sqlite3.Row
    return connection


def create_schema(connection: sqlite3.Connection) -> None:
    """Create the calls table if it does not exist."""
    connection.executescript(SCHEMA)
    connection.commit()


def flatten_call(call: dict) -> dict:
    """Turn a nested call record into a flat row for the calls table."""
    return {
        "call_id": call["call_id"],
        "started_at": call["started_at"],
        "duration_sec": call["duration_sec"],
        "asr_confidence": call["asr"]["confidence"],
        "asr_latency_ms": call["asr"]["latency_ms"],
        "asr_word_count": call["asr"]["word_count"],
        "transcript": call["asr"]["transcript"],
        "llm_intent": call["llm"]["intent"],
        "llm_intent_confidence": call["llm"]["intent_confidence"],
        "llm_latency_ms": call["llm"]["latency_ms"],
        "tts_latency_ms": call["tts"]["latency_ms"],
        "dropout_ratio": call["audio"]["dropout_ratio"],
        "snr_db": call["audio"]["snr_db"],
        "outcome": call["outcome"],
        "failure_mode": call["failure_mode"],
    }


def insert_calls(connection: sqlite3.Connection, calls: list[dict]) -> int:
    """Insert call records and return the number that were written."""
    rows = [flatten_call(call) for call in calls]
    connection.executemany(INSERT_SQL, rows)
    connection.commit()
    return len(rows)


def load_jsonl(path: Path | str) -> list[dict]:
    """Read a JSON Lines file of call records."""
    with Path(path).open("r", encoding="utf-8") as handle:
        return [json.loads(line) for line in handle if line.strip()]


def fetch_all(connection: sqlite3.Connection, sql: str) -> list[sqlite3.Row]:
    """Run one query and return all rows."""
    return connection.execute(sql).fetchall()


def run_query_file(connection: sqlite3.Connection, sql_path: Path | str) -> list[sqlite3.Row]:
    """Run the SQL file at ``sql_path`` and return its rows."""
    sql = Path(sql_path).read_text(encoding="utf-8")
    return fetch_all(connection, sql)


def build_database(jsonl_path: Path | str, db_path: Path | str) -> sqlite3.Connection:
    """Create the database, load the JSONL file and return the connection."""
    db_path = Path(db_path)
    db_path.parent.mkdir(parents=True, exist_ok=True)
    connection = connect(db_path)
    create_schema(connection)
    insert_calls(connection, load_jsonl(jsonl_path))
    return connection


def main() -> None:
    """Build the SQLite database from a JSONL file."""
    parser = argparse.ArgumentParser(description="Load voice calls into SQLite.")
    parser.add_argument("--jsonl", type=Path, default=Path("data/calls.jsonl"))
    parser.add_argument("--db", type=Path, default=Path("data/calls.db"))
    args = parser.parse_args()

    connection = build_database(args.jsonl, args.db)
    total = connection.execute("SELECT COUNT(*) FROM calls").fetchone()[0]
    print(f"Loaded {total} calls into {args.db}")
    connection.close()


if __name__ == "__main__":
    main()
