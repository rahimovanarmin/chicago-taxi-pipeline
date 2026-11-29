CREATE INDEX IF NOT EXISTS idx_fact_date_revenue ON gold.fact_trip (date_key) INCLUDE (total);
CREATE INDEX IF NOT EXISTS idx_fact_pickup_date ON gold.fact_trip (pickup_area, date_key) INCLUDE (fare);
CREATE INDEX IF NOT EXISTS idx_fact_payment_date ON gold.fact_trip (payment_type, date_key) INCLUDE (tips);
