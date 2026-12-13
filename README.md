# voice-call-debugger

A small toolkit to debug a voice-agent call pipeline: generate synthetic
calls, store them in SQLite, find the root cause of each failure and score
the analyser against the labels.

## Layout

| Path | Purpose |
| --- | --- |
| `src/generator.py` | Make synthetic call records with known failure labels |
| `src/db.py` | Load records into SQLite and run the SQL files |
| `src/rca.py` | Pick the root cause of a failed call from its stage metrics |
| `src/eval.py` | Score RCA predictions against the labels |
| `queries/` | SQL files for failure counts, daily rates, latency, worst calls |
| `tests/` | pytest tests |
| `data/` | Generated files (not committed) |
| `failure_modes.md` | What each failure mode means and how to find it |

## Setup

```bash
python3.11 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

Put API keys in a `.env` file at the project root. Never commit them.

## Run

```bash
python src/generator.py --count 500 --seed 7   # writes data/calls.jsonl
python src/db.py                               # writes data/calls.db
python src/rca.py                              # prints predicted modes
python src/eval.py                             # writes data/eval_report.json
```

Run one query:

```bash
sqlite3 data/calls.db < queries/failure_mode_counts.sql
```

## Tests

```bash
python -m pytest
```

## Stack

Python 3.11, SQLite, FastAPI, pytest. FastAPI is installed for an HTTP
layer when it is needed; there is no web server in the code yet.
