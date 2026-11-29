CREATE SCHEMA IF NOT EXISTS gold;
CREATE TABLE IF NOT EXISTS gold.dim_date (date_key date PRIMARY KEY);
CREATE TABLE IF NOT EXISTS gold.dim_payment (payment_type text PRIMARY KEY);
CREATE TABLE IF NOT EXISTS gold.dim_taxi (
 taxi_key bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
 taxi_id text NOT NULL, company text NOT NULL, valid_from timestamp NOT NULL,
 valid_to timestamp, UNIQUE(taxi_id,valid_from));
CREATE TABLE IF NOT EXISTS gold.fact_trip (
 trip_id text PRIMARY KEY, date_key date REFERENCES gold.dim_date,
 taxi_key bigint REFERENCES gold.dim_taxi, payment_type text REFERENCES gold.dim_payment,
 pickup_area integer, dropoff_area integer, miles numeric, seconds numeric,
 fare numeric, tips numeric, total numeric,
 reported_company text NOT NULL, company_conflict boolean NOT NULL);

CREATE INDEX IF NOT EXISTS silver_taxi_time_idx ON silver.trips(taxi_id,trip_start_timestamp);
CREATE INDEX IF NOT EXISTS fact_taxi_idx ON gold.fact_trip(taxi_key);
