-- Compare median and slow-end latency of each stage in milliseconds.
-- SQLite has no percentile function, so use AVG and MAX as simple signals.
SELECT
    ROUND(AVG(asr_latency_ms)) AS asr_avg_ms,
    ROUND(MAX(asr_latency_ms)) AS asr_max_ms,
    ROUND(AVG(llm_latency_ms)) AS llm_avg_ms,
    ROUND(MAX(llm_latency_ms)) AS llm_max_ms,
    ROUND(AVG(tts_latency_ms)) AS tts_avg_ms,
    ROUND(MAX(tts_latency_ms)) AS tts_max_ms
FROM calls;
