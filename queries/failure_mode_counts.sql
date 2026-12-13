-- Count calls per failure mode and show the share of all calls.
SELECT
    failure_mode,
    COUNT(*) AS calls,
    ROUND(100.0 * COUNT(*) / (SELECT COUNT(*) FROM calls), 2) AS percent
FROM calls
GROUP BY failure_mode
ORDER BY calls DESC;
