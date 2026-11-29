-- Run after creating the covering indexes and VACUUM (ANALYZE, PARALLEL 0).
-- Each query is warmed once and measured three times in each mode.
-- A forced sequential baseline is not the same as dropping indexes.

-- Index scans off
BEGIN;
SET LOCAL enable_indexscan = off;
SET LOCAL enable_indexonlyscan = off;
SET LOCAL enable_bitmapscan = off;
-- Query 1, warm-up
EXPLAIN (ANALYZE, BUFFERS) SELECT date_key, COUNT(*) AS trips, SUM(total) AS revenue FROM gold.fact_trip WHERE date_key BETWEEN '2024-02-01' AND '2024-02-07' GROUP BY date_key ORDER BY date_key;
-- Query 1, measurement 1
EXPLAIN (ANALYZE, BUFFERS) SELECT date_key, COUNT(*) AS trips, SUM(total) AS revenue FROM gold.fact_trip WHERE date_key BETWEEN '2024-02-01' AND '2024-02-07' GROUP BY date_key ORDER BY date_key;
-- Query 1, measurement 2
EXPLAIN (ANALYZE, BUFFERS) SELECT date_key, COUNT(*) AS trips, SUM(total) AS revenue FROM gold.fact_trip WHERE date_key BETWEEN '2024-02-01' AND '2024-02-07' GROUP BY date_key ORDER BY date_key;
-- Query 1, measurement 3
EXPLAIN (ANALYZE, BUFFERS) SELECT date_key, COUNT(*) AS trips, SUM(total) AS revenue FROM gold.fact_trip WHERE date_key BETWEEN '2024-02-01' AND '2024-02-07' GROUP BY date_key ORDER BY date_key;
-- Query 2, warm-up
EXPLAIN (ANALYZE, BUFFERS) SELECT date_key, COUNT(*) AS trips, AVG(fare) AS average_fare FROM gold.fact_trip WHERE pickup_area = 8 AND date_key BETWEEN '2024-02-01' AND '2024-02-15' GROUP BY date_key ORDER BY date_key;
-- Query 2, measurement 1
EXPLAIN (ANALYZE, BUFFERS) SELECT date_key, COUNT(*) AS trips, AVG(fare) AS average_fare FROM gold.fact_trip WHERE pickup_area = 8 AND date_key BETWEEN '2024-02-01' AND '2024-02-15' GROUP BY date_key ORDER BY date_key;
-- Query 2, measurement 2
EXPLAIN (ANALYZE, BUFFERS) SELECT date_key, COUNT(*) AS trips, AVG(fare) AS average_fare FROM gold.fact_trip WHERE pickup_area = 8 AND date_key BETWEEN '2024-02-01' AND '2024-02-15' GROUP BY date_key ORDER BY date_key;
-- Query 2, measurement 3
EXPLAIN (ANALYZE, BUFFERS) SELECT date_key, COUNT(*) AS trips, AVG(fare) AS average_fare FROM gold.fact_trip WHERE pickup_area = 8 AND date_key BETWEEN '2024-02-01' AND '2024-02-15' GROUP BY date_key ORDER BY date_key;
-- Query 3, warm-up
EXPLAIN (ANALYZE, BUFFERS) SELECT COUNT(*) AS trips, SUM(tips) AS total_tips FROM gold.fact_trip WHERE payment_type = 'Cash' AND date_key BETWEEN '2024-02-01' AND '2024-02-07';
-- Query 3, measurement 1
EXPLAIN (ANALYZE, BUFFERS) SELECT COUNT(*) AS trips, SUM(tips) AS total_tips FROM gold.fact_trip WHERE payment_type = 'Cash' AND date_key BETWEEN '2024-02-01' AND '2024-02-07';
-- Query 3, measurement 2
EXPLAIN (ANALYZE, BUFFERS) SELECT COUNT(*) AS trips, SUM(tips) AS total_tips FROM gold.fact_trip WHERE payment_type = 'Cash' AND date_key BETWEEN '2024-02-01' AND '2024-02-07';
-- Query 3, measurement 3
EXPLAIN (ANALYZE, BUFFERS) SELECT COUNT(*) AS trips, SUM(tips) AS total_tips FROM gold.fact_trip WHERE payment_type = 'Cash' AND date_key BETWEEN '2024-02-01' AND '2024-02-07';
COMMIT;

-- Index scans on
BEGIN;
SET LOCAL enable_indexscan = on;
SET LOCAL enable_indexonlyscan = on;
SET LOCAL enable_bitmapscan = on;
-- Query 1, warm-up
EXPLAIN (ANALYZE, BUFFERS) SELECT date_key, COUNT(*) AS trips, SUM(total) AS revenue FROM gold.fact_trip WHERE date_key BETWEEN '2024-02-01' AND '2024-02-07' GROUP BY date_key ORDER BY date_key;
-- Query 1, measurement 1
EXPLAIN (ANALYZE, BUFFERS) SELECT date_key, COUNT(*) AS trips, SUM(total) AS revenue FROM gold.fact_trip WHERE date_key BETWEEN '2024-02-01' AND '2024-02-07' GROUP BY date_key ORDER BY date_key;
-- Query 1, measurement 2
EXPLAIN (ANALYZE, BUFFERS) SELECT date_key, COUNT(*) AS trips, SUM(total) AS revenue FROM gold.fact_trip WHERE date_key BETWEEN '2024-02-01' AND '2024-02-07' GROUP BY date_key ORDER BY date_key;
-- Query 1, measurement 3
EXPLAIN (ANALYZE, BUFFERS) SELECT date_key, COUNT(*) AS trips, SUM(total) AS revenue FROM gold.fact_trip WHERE date_key BETWEEN '2024-02-01' AND '2024-02-07' GROUP BY date_key ORDER BY date_key;
-- Query 2, warm-up
EXPLAIN (ANALYZE, BUFFERS) SELECT date_key, COUNT(*) AS trips, AVG(fare) AS average_fare FROM gold.fact_trip WHERE pickup_area = 8 AND date_key BETWEEN '2024-02-01' AND '2024-02-15' GROUP BY date_key ORDER BY date_key;
-- Query 2, measurement 1
EXPLAIN (ANALYZE, BUFFERS) SELECT date_key, COUNT(*) AS trips, AVG(fare) AS average_fare FROM gold.fact_trip WHERE pickup_area = 8 AND date_key BETWEEN '2024-02-01' AND '2024-02-15' GROUP BY date_key ORDER BY date_key;
-- Query 2, measurement 2
EXPLAIN (ANALYZE, BUFFERS) SELECT date_key, COUNT(*) AS trips, AVG(fare) AS average_fare FROM gold.fact_trip WHERE pickup_area = 8 AND date_key BETWEEN '2024-02-01' AND '2024-02-15' GROUP BY date_key ORDER BY date_key;
-- Query 2, measurement 3
EXPLAIN (ANALYZE, BUFFERS) SELECT date_key, COUNT(*) AS trips, AVG(fare) AS average_fare FROM gold.fact_trip WHERE pickup_area = 8 AND date_key BETWEEN '2024-02-01' AND '2024-02-15' GROUP BY date_key ORDER BY date_key;
-- Query 3, warm-up
EXPLAIN (ANALYZE, BUFFERS) SELECT COUNT(*) AS trips, SUM(tips) AS total_tips FROM gold.fact_trip WHERE payment_type = 'Cash' AND date_key BETWEEN '2024-02-01' AND '2024-02-07';
-- Query 3, measurement 1
EXPLAIN (ANALYZE, BUFFERS) SELECT COUNT(*) AS trips, SUM(tips) AS total_tips FROM gold.fact_trip WHERE payment_type = 'Cash' AND date_key BETWEEN '2024-02-01' AND '2024-02-07';
-- Query 3, measurement 2
EXPLAIN (ANALYZE, BUFFERS) SELECT COUNT(*) AS trips, SUM(tips) AS total_tips FROM gold.fact_trip WHERE payment_type = 'Cash' AND date_key BETWEEN '2024-02-01' AND '2024-02-07';
-- Query 3, measurement 3
EXPLAIN (ANALYZE, BUFFERS) SELECT COUNT(*) AS trips, SUM(tips) AS total_tips FROM gold.fact_trip WHERE payment_type = 'Cash' AND date_key BETWEEN '2024-02-01' AND '2024-02-07';
COMMIT;
