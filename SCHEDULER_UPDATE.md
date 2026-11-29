# Scheduler and performance indexes

Extract this patch into the existing project. Preserve `.env` and the named database volume. Build the scheduler with `docker compose --profile scheduled build scheduler`.

For a bounded manual demonstration, use `docker compose --profile scheduled run -d --name taxi-scheduler-test -e SCHEDULE_INTERVAL_SECONDS=10 scheduler --start 2024-03-15 --end 2024-03-17`. Inspect logs until two successful batches appear, then stop and remove only that test container. Check the run history for two new successful runs. This demonstrates repeated execution without downloading new data. It does not test live refresh.

For normal daily operation, use `docker compose --profile scheduled up -d scheduler`. It immediately runs the default rolling 30-day refresh, then waits 86400 seconds after completion. Stop it with `docker compose --profile scheduled stop scheduler`. The interval is measured after completion, not a fixed wall-clock time.

Apply the performance indexes explicitly after schema creation by running sql/05_performance_indexes.sql with psql. Existing indexes are preserved. No live database or Docker tests were executed for this patch.
