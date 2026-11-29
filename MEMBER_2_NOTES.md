# Member 2 — Database and analytics
Own taxi/loading.py, Gold migrations, analytics, verification and benchmark SQL, and PERFORMANCE_REPORT.md. Explain natural versus surrogate keys, affected taxi rebuilds, deterministic same-time company conflict policy and covering indexes. The observed benchmark is on 1,093,671 facts. Verify final snapshot links and review missing taxi IDs and partial-month comparisons. Coordinate integration-test changes with Member 3. Make meaningful reviewed contributions and disclose assistance accurately.

# Member 2 - Database and Analytics

## 1. Responsibilities

- Database architecture and Gold layer development
- Star schema and dimensional modelling
- Slowly Changing Dimension Type 2 (SCD2)
- Silver and Gold data loading
- Company conflict handling
- Analytical SQL queries
- Database performance optimisation
- Data integrity verification

## 2. Module Overview

| File | Purpose |
|---|---|
| `taxi/loading.py` | Silver and Gold data loading |
| `sql/02_gold.sql` | Gold layer and dimensional modelling |
| `sql/04_company_conflicts.sql` | Company conflict management |
| `sql/05_performance_indexes.sql` | Query performance optimisation |
| `sql/analytics.sql` | Analytical SQL queries |
| `sql/benchmark.sql` | Query performance benchmarking |
| `sql/verify_company_conflicts.sql` | Data integrity verification |
| `PERFORMANCE_REPORT.md` | Performance results and methodology |

## 3. Dimensional Modelling

The Gold layer uses a star schema to support analytical queries efficiently.

Natural keys identify entities from the source data, while surrogate keys identify dimension records and support historical relationships.

SCD Type 2 preserves historical changes in taxi company information through separate dimension versions and validity periods.

## 4. Company Conflict Handling

The pipeline applies a deterministic policy when conflicting company information is reported for the same taxi at the same timestamp.

The original reported company information is preserved, and affected records are flagged for further investigation.

This approach supports historical consistency and source-data transparency.

## 5. Analytical SQL

Analytical queries are designed to support reporting and investigation of Chicago taxi trips.

The analytical layer supports the examination of trip activity, financial measurements and geographical patterns.

## 6. Performance Optimisation

Database indexes improve analytical query performance by reducing unnecessary data scanning.

The shared project benchmarks were conducted on 1,093,671 fact records.

| Query | Before | After |
|---|---:|---:|
| Q1 | 182.094 ms | 50.624 ms |
| Q2 | 159.050 ms | 23.590 ms |
| Q3 | 162.805 ms | 17.283 ms |

The benchmark compared execution with index scans disabled and enabled rather than physically removing indexes.

Detailed methodology and results are available in `PERFORMANCE_REPORT.md`.

## 7. Data Integrity Verification

The database verification scripts support checks for:

- Duplicate trip identifiers
- Historical dimension relationships
- SCD2 validity periods
- Company conflict flags
- Source company information consistency

The shared project's local integration test suite previously completed successfully with 7/7 tests passing.

These are shared project results rather than independently executed Member 2 tests.

## 8. Known Limitations

- Missing taxi identifiers require careful interpretation.
- Conflicting source company information may not be independently resolvable.
- Partial-month comparisons may introduce misleading conclusions.
- Benchmark results depend on hardware, database configuration and caching.
- Final GitHub Actions verification remains pending.

## 9. AI Assistance and Individual Contributions

AI assistance was used in preparing the initial project materials and technical documentation.

Individual contributions, code modifications and peer reviews should be recorded accurately through GitHub commits and pull requests.

Existing shared project results should not be presented as independently conducted experiments.
