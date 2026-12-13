-- Failure rate per day. A failed call has outcome = 'failure'.
SELECT
    substr(started_at, 1, 10) AS day,
    COUNT(*) AS calls,
    SUM(CASE WHEN outcome = 'failure' THEN 1 ELSE 0 END) AS failures,
    ROUND(100.0 * SUM(CASE WHEN outcome = 'failure' THEN 1 ELSE 0 END) / COUNT(*), 2) AS failure_rate
FROM calls
GROUP BY day
ORDER BY day;
