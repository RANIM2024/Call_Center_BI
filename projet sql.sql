SELECT 'dim_date' AS table_name, COUNT(*) AS total FROM dim_date
UNION ALL
SELECT 'dim_agent', COUNT(*) FROM dim_agent
UNION ALL
SELECT 'dim_queue', COUNT(*) FROM dim_queue
UNION ALL
SELECT 'dim_reason', COUNT(*) FROM dim_reason
UNION ALL
SELECT 'fact_calls', COUNT(*) FROM fact_calls;