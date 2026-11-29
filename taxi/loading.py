def publish(conn):
    """Publish atomically and rebuild history only for affected taxis."""
    conn.execute("""CREATE TEMP TABLE affected_taxis ON COMMIT DROP AS
        SELECT taxi_id FROM staged UNION SELECT s.taxi_id FROM silver.trips s JOIN staged t USING(trip_id)""")
    conn.execute('CREATE UNIQUE INDEX ON affected_taxis(taxi_id)')
    conn.execute("""INSERT INTO silver.trips SELECT DISTINCT ON (trip_id) * FROM staged
        ORDER BY trip_id, trip_start_timestamp DESC, company, taxi_id, trip_end_timestamp,
        trip_miles, trip_seconds, fare, tips, trip_total, payment_type,
        pickup_community_area, dropoff_community_area
        ON CONFLICT (trip_id) DO UPDATE SET
        trip_start_timestamp=excluded.trip_start_timestamp, trip_end_timestamp=excluded.trip_end_timestamp,
        trip_miles=excluded.trip_miles, trip_seconds=excluded.trip_seconds, fare=excluded.fare,
        tips=excluded.tips, trip_total=excluded.trip_total, taxi_id=excluded.taxi_id,
        company=excluded.company, payment_type=excluded.payment_type,
        pickup_community_area=excluded.pickup_community_area, dropoff_community_area=excluded.dropoff_community_area""")
    conn.execute("""DELETE FROM gold.fact_trip f USING gold.dim_taxi d, affected_taxis a
        WHERE f.taxi_key=d.taxi_key AND d.taxi_id=a.taxi_id""")
    conn.execute("""INSERT INTO gold.dim_date SELECT DISTINCT trip_start_timestamp::date FROM silver.trips ON CONFLICT DO NOTHING""")
    conn.execute("""INSERT INTO gold.dim_payment SELECT DISTINCT payment_type FROM silver.trips ON CONFLICT DO NOTHING""")
    conn.execute("""CREATE TEMP TABLE taxi_versions ON COMMIT DROP AS
        WITH observations AS (
          SELECT DISTINCT ON (taxi_id,trip_start_timestamp) taxi_id,company,trip_start_timestamp AS ts
          FROM silver.trips JOIN affected_taxis USING(taxi_id) ORDER BY taxi_id,trip_start_timestamp,(company='Unknown'),company
        ), changes AS (
          SELECT *, lag(company) OVER (PARTITION BY taxi_id ORDER BY ts) AS previous FROM observations
        ), versions AS (SELECT * FROM changes WHERE previous IS DISTINCT FROM company)
        SELECT taxi_id,company,ts AS valid_from,lead(ts) OVER (PARTITION BY taxi_id ORDER BY ts) AS valid_to FROM versions""")
    conn.execute("""INSERT INTO gold.dim_taxi(taxi_id,company,valid_from,valid_to) SELECT * FROM taxi_versions
        ON CONFLICT(taxi_id,valid_from) DO UPDATE SET company=excluded.company,valid_to=excluded.valid_to""")
    conn.execute("""DELETE FROM gold.dim_taxi d WHERE d.taxi_id IN (SELECT taxi_id FROM affected_taxis) AND NOT EXISTS (SELECT 1 FROM taxi_versions v WHERE v.taxi_id=d.taxi_id AND v.valid_from=d.valid_from)""")
    conn.execute("""INSERT INTO gold.fact_trip (trip_id,date_key,taxi_key,payment_type,pickup_area,dropoff_area,miles,seconds,fare,tips,total,reported_company,company_conflict)
        SELECT s.trip_id,s.trip_start_timestamp::date,d.taxi_key,s.payment_type,
          s.pickup_community_area,s.dropoff_community_area,s.trip_miles,s.trip_seconds,s.fare,s.tips,s.trip_total,s.company,(s.company IS DISTINCT FROM d.company)
        FROM silver.trips s JOIN affected_taxis a ON s.taxi_id=a.taxi_id JOIN gold.dim_taxi d ON s.taxi_id=d.taxi_id
          AND s.trip_start_timestamp>=d.valid_from AND (d.valid_to IS NULL OR s.trip_start_timestamp<d.valid_to)""")
