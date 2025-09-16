-- Test SQL Query: Daily transaction aggregation
SELECT
    customer_id,
    COUNT(transaction_id) AS txn_count,
    SUM(amount) AS total_amount,
    AVG(amount) AS avg_amount,
    MAX(amount) AS max_amount,
    MIN(amount) AS min_amount
FROM transactions
WHERE txn_date = CURRENT_DATE
GROUP BY customer_id
ORDER BY total_amount DESC
LIMIT 100;
