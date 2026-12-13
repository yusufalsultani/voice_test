# Project rules for voice-call-debugger

## Stack

- Python 3.11
- SQLite for storage
- FastAPI for any HTTP interface
- pytest for tests

## Code rules

- Use small, readable functions.
- Add a docstring to every function.
- Do not add frameworks beyond Python 3.11, SQLite, FastAPI and pytest unless the user asks.
- Explain what each file does after you create it.
- Never hardcode API keys. Read them from a `.env` file.
- Keep generated files in `data/`. Do not commit them.

## Layout

- `src/` holds the Python modules.
- `queries/` holds the SQL files.
- `tests/` holds the pytest tests.
