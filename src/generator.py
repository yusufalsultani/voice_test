"""Generate synthetic voice-call records for the debugger.

Each record holds the metrics of one voice-agent pipeline run
(audio, speech-to-text, language model, text-to-speech) and a label
that names the failure mode. The label ``ok`` means the call succeeded.

Usage:
    python src/generator.py --count 500 --seed 7 --out data/calls.jsonl
"""

from __future__ import annotations

import argparse
import json
import random
from datetime import datetime, timedelta, timezone
from pathlib import Path

FAILURE_MODES = (
    "ok",
    "no_speech",
    "network_dropout",
    "low_asr_confidence",
    "asr_latency",
    "llm_wrong_intent",
    "llm_latency",
    "tts_latency",
)

MODE_WEIGHTS = {
    "ok": 40,
    "no_speech": 8,
    "network_dropout": 8,
    "low_asr_confidence": 10,
    "asr_latency": 8,
    "llm_wrong_intent": 10,
    "llm_latency": 8,
    "tts_latency": 8,
}

INTENTS = (
    "book_appointment",
    "cancel_booking",
    "check_balance",
    "talk_to_agent",
    "opening_hours",
)

TRANSCRIPTS = (
    "I want to book an appointment for Tuesday.",
    "Can you cancel my booking from last week?",
    "What is my account balance?",
    "Please connect me to a human agent.",
    "When do you open on Saturday?",
)


def _pick_mode(rng: random.Random) -> str:
    """Choose one failure mode using the configured weights."""
    modes = list(MODE_WEIGHTS)
    weights = [MODE_WEIGHTS[mode] for mode in modes]
    return rng.choices(modes, weights=weights, k=1)[0]


def _base_call(call_id: str, started_at: datetime, rng: random.Random) -> dict:
    """Build a healthy call record with normal stage metrics."""
    return {
        "call_id": call_id,
        "started_at": started_at.isoformat(),
        "duration_sec": round(rng.uniform(20, 180), 1),
        "audio": {
            "snr_db": round(rng.uniform(18, 35), 1),
            "dropout_ratio": round(rng.uniform(0.0, 0.02), 3),
        },
        "asr": {
            "confidence": round(rng.uniform(0.80, 0.99), 3),
            "latency_ms": round(rng.uniform(150, 700), 0),
            "word_count": rng.randint(4, 14),
            "transcript": rng.choice(TRANSCRIPTS),
        },
        "llm": {
            "intent": rng.choice(INTENTS),
            "intent_confidence": round(rng.uniform(0.75, 0.99), 3),
            "latency_ms": round(rng.uniform(300, 1200), 0),
            "response_tokens": rng.randint(10, 90),
        },
        "tts": {"latency_ms": round(rng.uniform(120, 700), 0)},
        "outcome": "success",
        "failure_mode": "ok",
    }


def _apply_mode(call: dict, mode: str, rng: random.Random) -> dict:
    """Change the stage metrics of a call to match one failure mode."""
    if mode == "no_speech":
        call["asr"]["word_count"] = 0
        call["asr"]["confidence"] = 0.0
        call["asr"]["transcript"] = ""
        call["duration_sec"] = round(rng.uniform(2, 10), 1)
    elif mode == "network_dropout":
        call["audio"]["dropout_ratio"] = round(rng.uniform(0.25, 0.9), 3)
        call["audio"]["snr_db"] = round(rng.uniform(2, 10), 1)
        call["asr"]["confidence"] = round(rng.uniform(0.2, 0.5), 3)
    elif mode == "low_asr_confidence":
        call["asr"]["confidence"] = round(rng.uniform(0.15, 0.45), 3)
        call["audio"]["snr_db"] = round(rng.uniform(6, 14), 1)
    elif mode == "asr_latency":
        call["asr"]["latency_ms"] = round(rng.uniform(1600, 4000), 0)
    elif mode == "llm_wrong_intent":
        call["llm"]["intent"] = "unknown"
        call["llm"]["intent_confidence"] = round(rng.uniform(0.10, 0.35), 3)
    elif mode == "llm_latency":
        call["llm"]["latency_ms"] = round(rng.uniform(2500, 8000), 0)
    elif mode == "tts_latency":
        call["tts"]["latency_ms"] = round(rng.uniform(1800, 5000), 0)

    call["failure_mode"] = mode
    call["outcome"] = "success" if mode == "ok" else "failure"
    return call


def generate_call(index: int, started_at: datetime, rng: random.Random) -> dict:
    """Return one complete call record with a labeled failure mode."""
    mode = _pick_mode(rng)
    call = _base_call(f"call-{index:05d}", started_at, rng)
    return _apply_mode(call, mode, rng)


def generate_calls(count: int, seed: int = 7) -> list[dict]:
    """Return ``count`` deterministic call records for a given seed."""
    rng = random.Random(seed)
    start = datetime(2026, 1, 1, tzinfo=timezone.utc)
    return [
        generate_call(i, start + timedelta(minutes=3 * i), rng)
        for i in range(count)
    ]


def write_jsonl(path: Path, calls: list[dict]) -> Path:
    """Write call records to a JSON Lines file and return its path."""
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as handle:
        for call in calls:
            handle.write(json.dumps(call) + "\n")
    return path


def main() -> None:
    """Parse arguments, generate calls and write them to disk."""
    parser = argparse.ArgumentParser(description="Generate synthetic voice calls.")
    parser.add_argument("--count", type=int, default=500)
    parser.add_argument("--seed", type=int, default=7)
    parser.add_argument("--out", type=Path, default=Path("data/calls.jsonl"))
    args = parser.parse_args()

    calls = generate_calls(args.count, args.seed)
    path = write_jsonl(args.out, calls)
    print(f"Wrote {len(calls)} calls to {path}")


if __name__ == "__main__":
    main()
