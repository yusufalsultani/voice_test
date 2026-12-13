-- Which intents fail most often, and how often the intent was "unknown".
SELECT
    llm_intent,
    COUNT(*) AS calls,
    SUM(CASE WHEN outcome = 'failure' THEN 1 ELSE 0 END) AS failures,
    ROUND(AVG(llm_intent_confidence), 3) AS avg_intent_confidence
FROM calls
GROUP BY llm_intent
ORDER BY failures DESC;
