# Performance Evaluation — Chicago Taxi Trips

## Environment and scale
Observed on 26 November 2026 in the operator's Windows Docker Desktop / WSL2 environment: PostgreSQL 16.16, Python 3.12.16, 12 logical CPUs exposed to Docker, approximately 2.764 GiB Docker RAM. The benchmark snapshot contained 1,093,671 facts and the database was 2,310 MB before the company metadata migration and new indexes. The later recovery batch increased the final fact count to 1,132,745; the timings below refer to the earlier snapshot, not the larger dataset.

## Method
Three queries were examined using EXPLAIN (ANALYZE, BUFFERS). Initial plans used parallel sequential scans. Covering B-tree indexes were created for date/revenue, pickup/date/fare and payment/date/tips. VACUUM (ANALYZE) initially failed due to shared-memory exhaustion; /dev/shm was 64 MB. VACUUM (ANALYZE, PARALLEL 0) succeeded. The final comparison used one warm-up and three measured executions per query/mode; the baseline disabled index, index-only and bitmap scans for its session. The optimized mode enabled them. The median is reported in milliseconds.

| Query | Sequential samples (ms) | Indexed samples (ms) | Sequential median | Indexed median | Reduction | Speedup |
|---|---|---|---:|---:|---:|---:|
| Daily revenue | 214.255, 182.094, 174.073 | 50.581, 50.624, 51.863 | 182.094 | 50.624 | 72.20% | 3.60x |
| Regional demand | 158.026, 159.050, 160.161 | 23.116, 23.590, 24.914 | 159.050 | 23.590 | 85.17% | 6.74x |
| Payment analysis | 148.703, 167.259, 162.805 | 16.868, 17.283, 17.987 | 162.805 | 17.283 | 89.38% | 9.42x |

All optimized plans used index-only scans with zero heap fetches after maintenance. Mean of the three percentage reductions is about 82.25%. Equality filters lead the composite indexes; the range key follows; INCLUDE columns cover the aggregate inputs. Indexes add storage and write overhead.

## Initial single-run measurements (separate experiment)
| Query | Before ms | After ms | Shared reads before | Shared reads after | Heap fetches after |
|---|---:|---:|---:|---:|---:|
| Q1 | 232.765 | 237.243 | 32806 | 831 | 7723 |
| Q2 | 230.076 | 67.822 | 32709 | 170 | 3387 |
| Q3 | 202.026 | 44.334 | 32613 | 118 | 2312 |

The first index-only Q1 was slower despite fewer shared buffer reads. Cache, heap visibility and differences in parallelism may explain this. Shared buffer reads are not necessarily physical disk I/O. The final comparison was run after vacuum in both modes, not a comparison of vacuum versus no vacuum. It is a forced-plan baseline rather than physically absent indexes; cache and fixed mode order remain limitations. No causal claim about index-only effects beyond this experiment is made.

## Ingestion observations
Initial 22,318-row run: 162.856 seconds; cached repeat V1: 13.092 seconds; cached repeat V2: 8.473 seconds. These are not equivalent fresh-ingestion benchmarks. The final 39,074-row refresh took 251.878 seconds. No throughput claim for all batches is made.

## Reproduction
Apply sql/05_performance_indexes.sql, vacuum as above and run sql/benchmark.sql. Keep the original terminal EXPLAIN evidence alongside this report. Measurements are supplied by the local operator; the packaging environment did not execute PostgreSQL.
