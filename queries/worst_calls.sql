-- Failed calls with the weakest speech-to-text confidence.
SELECT
    call_id,
    started_at,
    failure_mode,
    asr_confidence,
    transcript
FROM calls
WHERE outcome = 'failure'
ORDER BY asr_confidence ASC
LIMIT 20;
