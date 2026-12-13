"""Tests for the synthetic call generator."""

from generator import FAILURE_MODES, generate_calls


def test_same_seed_gives_same_calls():
    """A fixed seed must produce identical records."""
    assert generate_calls(20, seed=3) == generate_calls(20, seed=3)


def test_labels_are_known_modes():
    """Every generated label must be one of the documented modes."""
    modes = {call["failure_mode"] for call in generate_calls(200, seed=1)}
    assert modes <= set(FAILURE_MODES)
    assert "ok" in modes


def test_latency_modes_raise_their_metric():
    """Injected latency faults must show up in the matching stage."""
    calls = generate_calls(500, seed=5)
    tts_faults = [c for c in calls if c["failure_mode"] == "tts_latency"]
    assert tts_faults
    assert all(c["tts"]["latency_ms"] > 1500 for c in tts_faults)


def test_failure_outcome_matches_label():
    """A call labeled ok succeeds and every other label fails."""
    for call in generate_calls(100, seed=9):
        expected = "success" if call["failure_mode"] == "ok" else "failure"
        assert call["outcome"] == expected
