"""Tests for the root cause analysis rules."""

from generator import generate_calls
from rca import analyze_call, summarize


def test_healthy_call_is_ok():
    """A call with normal metrics must pass every check."""
    call = {
        "call_id": "call-00000",
        "duration_sec": 40.0,
        "audio": {"snr_db": 26.0, "dropout_ratio": 0.0},
        "asr": {"confidence": 0.93, "latency_ms": 300, "word_count": 7, "transcript": "hi"},
        "llm": {"intent": "opening_hours", "intent_confidence": 0.9, "latency_ms": 500, "response_tokens": 20},
        "tts": {"latency_ms": 300},
        "outcome": "success",
        "failure_mode": "ok",
    }
    finding = analyze_call(call)
    assert finding["failure_mode"] == "ok"
    assert finding["reasons"]


def test_silent_call_is_no_speech():
    """Zero words in the transcript points to no speech."""
    call = generate_calls(500, seed=8)
    silent = next(c for c in call if c["failure_mode"] == "no_speech")
    assert analyze_call(silent)["failure_mode"] == "no_speech"


def test_dropout_wins_over_low_confidence():
    """A network fault is reported before the bad transcript it causes."""
    calls = generate_calls(500, seed=8)
    dropped = next(c for c in calls if c["failure_mode"] == "network_dropout")
    assert analyze_call(dropped)["failure_mode"] == "network_dropout"


def test_accuracy_on_generated_data():
    """The rules must match the labels on most generated calls."""
    calls = generate_calls(300, seed=11)
    findings = [analyze_call(call) for call in calls]
    correct = sum(f["failure_mode"] == c["failure_mode"] for f, c in zip(findings, calls))
    assert correct / len(calls) > 0.95


def test_summarize_counts_findings():
    """The summary must count each predicted mode."""
    findings = [
        {"failure_mode": "ok"},
        {"failure_mode": "ok"},
        {"failure_mode": "asr_latency"},
    ]
    assert summarize(findings) == {"ok": 2, "asr_latency": 1}
