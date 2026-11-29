CREATE SCHEMA IF NOT EXISTS ops;
CREATE TABLE IF NOT EXISTS ops.runs (
 run_id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY, batch_id text NOT NULL,
 started_at timestamptz DEFAULT now(), finished_at timestamptz,
 status text NOT NULL, total bigint, invalid bigint, error text);
