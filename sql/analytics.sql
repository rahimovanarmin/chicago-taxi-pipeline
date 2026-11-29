-- Monthly revenue and month-over-month growth.
WITH monthly AS (SELECT date_trunc('month',date_key) AS month,sum(total) AS revenue FROM gold.fact_trip GROUP BY 1),
previous AS (SELECT *,lag(revenue) OVER(ORDER BY month) AS prior FROM monthly)
SELECT *,100*(revenue-prior)/nullif(prior,0) AS growth_pct FROM previous;
-- Rank reported companies by recorded monthly revenue (not inferred SCD company).
WITH totals AS (SELECT date_trunc('month',f.date_key) AS month,f.reported_company AS company,sum(f.total) AS revenue
FROM gold.fact_trip f GROUP BY 1,2)
SELECT *,dense_rank() OVER(PARTITION BY month ORDER BY revenue DESC NULLS LAST) AS rank FROM totals;
-- Average recorded tips by payment type.
SELECT payment_type,count(*) AS trips,avg(tips) AS mean_tip FROM gold.fact_trip GROUP BY 1;
