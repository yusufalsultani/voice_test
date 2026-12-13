# Failure modes

Each mode has one injected signal in the synthetic data and one check in
`src/rca.py`. Thresholds live at the top of that file.

| Mode | Signal in the data | Usual cause | What to check |
| --- | --- | --- | --- |
| `ok` | All metrics inside normal ranges | — | — |
| `no_speech` | `asr.word_count == 0` | Caller silent, hold music, mic muted | VAD threshold, call start timing |
| `network_dropout` | `audio.dropout_ratio > 0.1` | Packet loss on the phone leg | Carrier path, jitter buffer, codec |
| `low_asr_confidence` | `asr.confidence < 0.55` | Noise, accent, poor mic | Audio SNR, ASR model, domain vocabulary |
| `asr_latency` | `asr.latency_ms > 1200` | Slow or overloaded recogniser | ASR queue depth, model size, GPU load |
| `llm_wrong_intent` | `llm.intent == "unknown"` or `llm.intent_confidence < 0.5` | Missing intent, vague prompt | Prompt, intent list, few-shot examples |
| `llm_latency` | `llm.latency_ms > 2000` | Long prompt, slow model, retries | Token count, timeout, provider latency |
| `tts_latency` | `tts.latency_ms > 1500` | Voice synth queue or long text | Text length, voice cache, provider |

## Ordering rule

`rca.py` checks the stages in pipeline order: speech, network, ASR
quality, ASR latency, intent, LLM latency, TTS latency. The first check
that fires is the root cause. Later reasons are kept as evidence, because
they are often a result of the first fault (bad audio causes a bad
transcript).

## Limits

- The thresholds are fixed. Real traffic may need per-tenant values.
- The rules cover one fault per call. Two at once report the earliest one.
- The eval set is synthetic. A pass rate above 95% here does not prove
  accuracy on production calls.
