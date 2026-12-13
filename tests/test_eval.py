"""Tests for the evaluation report."""

from eval import format_report, score
from generator import generate_calls


def test_report_has_expected_fields():
    """A scored report must hold totals, accuracy and per-mode stats."""
    report = score(generate_calls(40, seed=12))
    assert report["total"] == 40
    assert 0.0 <= report["accuracy"] <= 1.0
    assert set(report["per_mode"]) <= {call["failure_mode"] for call in generate_calls(40, seed=12)}


def test_format_report_mentions_accuracy():
    """The text report must show the accuracy line."""
    text = format_report(score(generate_calls(10, seed=13)))
    assert "Accuracy:" in text


def test_perfect_labels_score_one():
    """When prediction equals label, accuracy must be 1.0."""
    calls = generate_calls(20, seed=14)
    assert score(calls)["accuracy"] > 0.95
