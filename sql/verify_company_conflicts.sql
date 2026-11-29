-- A mismatch in the source company is retained, not silently corrected.
SELECT count(*) AS total_facts,
 count(*) FILTER (WHERE d.taxi_key IS NULL OR s.trip_id IS NULL OR d.taxi_id IS DISTINCT FROM s.taxi_id OR s.trip_start_timestamp < d.valid_from OR (d.valid_to IS NOT NULL AND s.trip_start_timestamp >= d.valid_to)) AS invalid_historical_links,
 count(*) FILTER (WHERE f.reported_company IS DISTINCT FROM s.company OR f.company_conflict IS DISTINCT FROM (s.company IS DISTINCT FROM d.company)) AS incorrect_source_metadata,
 count(*) FILTER (WHERE f.company_conflict) AS flagged_company_conflicts
FROM gold.fact_trip f LEFT JOIN silver.trips s USING(trip_id) LEFT JOIN gold.dim_taxi d USING(taxi_key);
-- Determine whether each mismatch has conflicting observations at the same time.
SELECT count(*) AS flagged_trips, count(*) FILTER (WHERE EXISTS (SELECT 1 FROM silver.trips t WHERE t.taxi_id=s.taxi_id AND t.trip_start_timestamp=s.trip_start_timestamp AND t.company IS DISTINCT FROM s.company)) AS same_time_conflicts
FROM gold.fact_trip f JOIN silver.trips s USING(trip_id) WHERE f.company_conflict;
