"""Root cause analysis (RCA) for failed voice calls.

The analyser reads the stage metrics of one call and returns the most
likely failure mode with the reasons that support it.

Usage:
    python src/rca.py --jsonl data/calls.jsonl
"""

from __future__ import annotations

import argparse
import json
from collections import Counter
from pathlib import Path

# Thresholds come from failure_modes.md.
ASR_CONFIDENCE_MIN = 0.55
ASR_LATENCY_MS_MAX = 1200
LLM_LATENCY_MS_MAX = 2000
LLM_INTENT_CONFIDENCE_MIN = 0.5
TTS_LATENCY_MS_MAX = 1500
DROPOUT_RATIO_MAX = 0.1


def check_no_speech(call: dict) -> str | None:
    """Return a reason when the caller said nothing usable."""
    if call["asr"]["word_count"] == 0:
        return "speech-to-text found no words in the audio"
    return None


def check_network_dropout(call: dict) -> str | None:
    """Return a reason when the audio stream lost too many packets."""
    if call["audio"]["dropout_ratio"] > DROPOUT_RATIO_MAX:
        return f"audio dropout ratio {call['audio']['dropout_ratio']} is above {DROPOUT_RATIO_MAX}"
    return None


def check_low_asr_confidence(call: dict) -> str | None:
    """Return a reason when speech-to-text was not sure about the words."""
    if call["asr"]["confidence"] < ASR_CONFIDENCE_MIN:
        return f"speech-to-text confidence {call['asr']['confidence']} is below {ASR_CONFIDENCE_MIN}"
    return None


def check_asr_latency(call: dict) -> str | None:
    """Return a reason when speech-to-text took too long."""
    if call["asr"]["latency_ms"] > ASR_LATENCY_MS_MAX:
        return f"speech-to-text latency {call['asr']['latency_ms']} ms is above {ASR_LATENCY_MS_MAX} ms"
    return None


def check_llm_wrong_intent(call: dict) -> str | None:
    """Return a reason when the language model did not understand the intent."""
    if call["llm"]["intent"] == "unknown":
        return "language model could not map the request to a known intent"
    if call["llm"]["intent_confidence"] < LLM_INTENT_CONFIDENCE_MIN:
        return f"intent confidence {call['llm']['intent_confidence']} is below {LLM_INTENT_CONFIDENCE_MIN}"
    return None


def check_llm_latency(call: dict) -> str | None:
    """Return a reason when the language model took too long."""
    if call["llm"]["latency_ms"] > LLM_LATENCY_MS_MAX:
        return f"language model latency {call['llm']['latency_ms']} ms is above {LLM_LATENCY_MS_MAX} ms"
    return None


def check_tts_latency(call: dict) -> str | None:
    """Return a reason when text-to-speech took too long."""
    if call["tts"]["latency_ms"] > TTS_LATENCY_MS_MAX:
        return f"text-to-speech latency {call['tts']['latency_ms']} ms is above {TTS_LATENCY_MS_MAX} ms"
    return None


# Order matters: a cause at the start of the pipeline wins over a later one.
CHECKS = (
    ("no_speech", check_no_speech),
    ("network_dropout", check_network_dropout),
    ("low_asr_confidence", check_low_asr_confidence),
    ("asr_latency", check_asr_latency),
    ("llm_wrong_intent", check_llm_wrong_intent),
    ("llm_latency", check_llm_latency),
    ("tts_latency", check_tts_latency),
)


def analyze_call(call: dict) -> dict:
    """Return the predicted failure mode and the reasons for one call."""
    reasons = []
    root_cause = None
    for mode, check in CHECKS:
        reason = check(call)
        if not reason:
            continue
        reasons.append(reason)
        if root_cause is None:
            # The earliest failing stage wins.
            root_cause = mode

    if root_cause is None:
        return {
            "call_id": call["call_id"],
            "failure_mode": "ok",
            "confidence": 0.8,
            "reasons": ["all stage metrics are inside the normal ranges"],
        }
    return {
        "call_id": call["call_id"],
        "failure_mode": root_cause,
        "confidence": 0.9,
        "reasons": reasons,
    }


def summarize(findings: list[dict]) -> dict:
    """Count predicted failure modes over a list of findings."""
    counts = Counter(finding["failure_mode"] for finding in findings)
    return dict(counts.most_common())


def main() -> None:
    """Analyse every call in a JSONL file and print the summary."""
    parser = argparse.ArgumentParser(description="Run RCA on voice calls.")
    parser.add_argument("--jsonl", type=Path, default=Path("data/calls.jsonl"))
    args = parser.parse_args()

    with args.jsonl.open("r", encoding="utf-8") as handle:
        calls = [json.loads(line) for line in handle if line.strip()]

    findings = [analyze_call(call) for call in calls]
    print(json.dumps(summarize(findings), indent=2))


if __name__ == "__main__":
    main()
