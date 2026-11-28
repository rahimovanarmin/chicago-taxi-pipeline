CREATE SCHEMA IF NOT EXISTS bronze;
CREATE SCHEMA IF NOT EXISTS silver;
CREATE TABLE IF NOT EXISTS bronze.pages (
 batch_id text NOT NULL, page_offset bigint NOT NULL, row_index integer NOT NULL,
 payload jsonb NOT NULL, PRIMARY KEY(batch_id,page_offset,row_index));
CREATE TABLE IF NOT EXISTS bronze.checkpoints (
 batch_id text PRIMARY KEY, next_offset bigint NOT NULL DEFAULT 0,
 complete boolean NOT NULL DEFAULT false);
CREATE TABLE IF NOT EXISTS bronze.quarantine (
 batch_id text NOT NULL, page_offset bigint NOT NULL, row_index integer NOT NULL,
 payload jsonb NOT NULL, reason text NOT NULL, PRIMARY KEY(batch_id,page_offset,row_index));
CREATE TABLE IF NOT EXISTS silver.trips (
 trip_id text PRIMARY KEY, trip_start_timestamp timestamp NOT NULL,
 trip_end_timestamp timestamp NOT NULL, trip_miles numeric, trip_seconds numeric,
 fare numeric, tips numeric, trip_total numeric, taxi_id text NOT NULL,
 company text NOT NULL, payment_type text NOT NULL,
 pickup_community_area integer, dropoff_community_area integer);
