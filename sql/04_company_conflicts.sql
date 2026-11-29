-- Apply once to an existing V2 database, before starting the updated pipeline.
BEGIN;
SELECT pg_advisory_xact_lock(2026);
ALTER TABLE gold.fact_trip ADD COLUMN IF NOT EXISTS reported_company text;
ALTER TABLE gold.fact_trip ADD COLUMN IF NOT EXISTS company_conflict boolean;
UPDATE gold.fact_trip f SET reported_company=s.company,
 company_conflict=(s.company IS DISTINCT FROM d.company)
FROM silver.trips s, gold.dim_taxi d
WHERE f.trip_id=s.trip_id AND f.taxi_key=d.taxi_key
AND (f.reported_company IS DISTINCT FROM s.company OR f.company_conflict IS DISTINCT FROM (s.company IS DISTINCT FROM d.company));
ALTER TABLE gold.fact_trip ALTER COLUMN reported_company SET NOT NULL;
ALTER TABLE gold.fact_trip ALTER COLUMN company_conflict SET NOT NULL;
COMMIT;
