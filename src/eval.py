"""Score the RCA output against the labels in generated data.

Usage:
    python src/eval.py --jsonl data/calls.jsonl --report data/eval_report.json
"""

from __future__ import annotations

import argparse
import json
from collections import defaultdict
from pathlib import Path

from rca import analyze_call


def load_calls(jsonl_path: Path | str) -> list[dict]:
    """Read call records from a JSON Lines file."""
    with Path(jsonl_path).open("r", encoding="utf-8") as handle:
        return [json.loads(line) for line in handle if line.strip()]


def score(calls: list[dict]) -> dict:
    """Compare predicted modes with labels and return accuracy and counts."""
    correct = 0
    per_mode = defaultdict(lambda: {"total": 0, "correct": 0})
    confusion: dict[str, dict[str, int]] = defaultdict(lambda: defaultdict(int))

    for call in calls:
        finding = analyze_call(call)
        expected = call["failure_mode"]
        predicted = finding["failure_mode"]
        per_mode[expected]["total"] += 1
        confusion[expected][predicted] += 1
        if predicted == expected:
            correct += 1
            per_mode[expected]["correct"] += 1

    total = len(calls)
    return {
        "total": total,
        "correct": correct,
        "accuracy": round(correct / total, 3) if total else 0.0,
        "per_mode": {mode: dict(stats) for mode, stats in sorted(per_mode.items())},
        "confusion": {mode: dict(row) for mode, row in sorted(confusion.items())},
    }


def format_report(report: dict) -> str:
    """Turn an evaluation report into short readable lines."""
    lines = [
        f"Calls: {report['total']}",
        f"Correct: {report['correct']}",
        f"Accuracy: {report['accuracy']}",
        "",
        "Per mode (correct / total):",
    ]
    for mode, stats in report["per_mode"].items():
        lines.append(f"  {mode:20s} {stats['correct']:4d} / {stats['total']:4d}")
    return "\n".join(lines)


def main() -> None:
    """Run the evaluation and write the report to disk."""
    parser = argparse.ArgumentParser(description="Evaluate the RCA rules.")
    parser.add_argument("--jsonl", type=Path, default=Path("data/calls.jsonl"))
    parser.add_argument("--report", type=Path, default=Path("data/eval_report.json"))
    args = parser.parse_args()

    report = score(load_calls(args.jsonl))
    args.report.parent.mkdir(parents=True, exist_ok=True)
    args.report.write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(format_report(report))
    print(f"\nReport written to {args.report}")


if __name__ == "__main__":
    main()
