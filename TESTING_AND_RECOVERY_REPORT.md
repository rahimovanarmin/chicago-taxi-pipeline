# Testing and Recovery — Observed evidence

Local operator results on 26 November 2026; no fabricated CI or Git evidence.

| Check | Observed result |
|---|---|
| Initial ingestion | 22,318 raw, 22,316 valid, 2 quarantined (invalid end timestamp) |
| Cached rerun | Same counts; successful runs 1 and 2 |
| V2 new batch | 13,449 valid; combined 35,765 facts |
| Pytest | 7 passed in 0.60 s; after SCD2 patch 7 passed in 1.34 s |
| Scale snapshot | 1,093,686 raw, 1,093,671 valid, 15 quarantine; zero duplicate fact IDs |
| SCD2 before patch | 2,791 taxis, 11,632 versions, 8,841 historical; 1,575 company mismatches, zero wrong taxi or validity period |
| SCD2 after patch | 1,575 flagged same-time conflicts; zero invalid historical links and incorrect source metadata at benchmark snapshot |
| Container kill | Checkpoint 5,000 before and after kill; resumed batch 39,074, complete=true; run 8 interrupted, run 9 success |
| Delayed database | First attempt exhausted retries; controlled 3-second restart succeeded, exit 0, run 10 success |
| Scheduler | Two successful executions (runs 11 and 12); run 13 interrupted at shutdown and reconciled on next startup |
| Refresh | Run 14 success; 39,074 records, zero invalid; final counts unchanged as expected |
| Final counts | Bronze 1,132,760; Silver and Gold 1,132,745 each; quarantine 15 (99.9987% valid raw records) |

## Automated test coverage
Three API contract/pagination tests, three validation tests, one PostgreSQL integration test covering repeat publication, SCD2 conflict retention and quality gate rejection. The first integration attempt used an incorrect password; reusing the container connection configuration resolved authentication. The integration test uses fixture records, not the live million-row database. The test's name includes resume, but the real kill/restart demonstration is the stronger evidence for mid-batch recovery.

## Remaining limitations and evidence
Final counts establish row-count stability, not byte-for-byte idempotency or source-update/deletion completeness. The historical-link verification was performed on the earlier 1,093,671-row snapshot; it has not been repeated on the final snapshot. The scheduled test used a completed historical batch; the normal rolling-window schedule has not been observed over a full day. CI workflow is configured but remote CI, pre-commit installation, branch protection and genuine reviews are not verified. Source contract failure before staging is not quarantined. The bounded startup retry is not indefinite. Preserve the local terminal logs/screenshots as evidence.
