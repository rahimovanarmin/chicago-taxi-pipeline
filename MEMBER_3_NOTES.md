# Member 3 — DevOps and orchestration
# Member 3 - DevOps and Orchestration

## 1. Responsibilities

- Docker containerisation
- Docker Compose orchestration
- Pipeline execution and scheduling
- Quality gate enforcement
- Pipeline run tracking
- Failure detection and recovery
- Integration testing
- GitHub Actions CI
- Pre-commit configuration

## 2. Module Overview

| File | Purpose |
|---|---|
| `Dockerfile` | Pipeline container image configuration |
| `compose.yaml` | Container and service orchestration |
| `taxi/pipeline.py` | Pipeline execution and quality gate |
| `taxi/scheduler.py` | Automated pipeline scheduling |
| `sql/03_runs.sql` | Pipeline execution history |
| `tests/test_integration.py` | End-to-end integration testing |
| `.github/workflows/` | Automated CI workflows |
| `.pre-commit-config.yaml` | Code quality checks |
| `SCHEDULER_UPDATE.md` | Scheduler documentation |
| `TESTING_AND_RECOVERY_REPORT.md` | Testing and recovery evidence |

## 3. Containerisation

The project uses Docker to provide a reproducible execution environment.

Docker Compose manages the pipeline and PostgreSQL services. Persistent database storage allows data to remain available across container restarts.

Environment variables provide configuration without embedding database credentials directly in the source code.

## 4. Pipeline Orchestration

The pipeline coordinates data ingestion, validation, staging and publication into the Silver and Gold layers.

Advisory locking helps prevent conflicting pipeline executions.

Transaction boundaries protect data consistency, while the quality gate prevents batches with excessive invalid records from being published.

5. Automated Scheduling

The scheduler uses a fixed-delay scheduling approach to execute the pipeline periodically.

Pipeline execution history is recorded in the ops.runs table, supporting monitoring and troubleshooting.

Interrupted-run reconciliation helps identify previously unfinished executions.

6. Failure Recovery

The shared project was tested against several failure scenarios:

Unexpected container termination

Temporary database unavailability

Malformed source records

Interrupted ingestion

Repeated batch execution

Checkpoint-based recovery allows ingestion to resume from previously committed progress.

Bounded startup retries help the pipeline recover from temporary database connection failures.

7. Testing Results

The shared local project was previously validated using Docker, PostgreSQL and Python 3.12.16.

Test Category

Result

API unit tests

3/3 passed

Validation unit tests

3/3 passed

Integration test

1/1 passed

Container failure recovery

Successful

Database failure recovery

Successful

Scheduler execution

Successful

Idempotency verification

Successful

The complete local test suite passed 7/7 tests in 1.43 seconds during the latest recorded execution.

These results represent shared project testing rather than independently executed Member 3 experiments.

8. Continuous Integration and Code Quality

GitHub Actions is configured to support automated project verification.

The pre-commit configuration provides a framework for code quality checks.

Remote CI execution, pre-commit verification and final peer review remain pending confirmation.

9. Known Limitations

External API availability may affect scheduled executions.

Fixed-delay scheduling does not guarantee exact execution times.

Recovery depends on persistent checkpoint and database storage.

Local test results do not guarantee successful remote CI execution.

Additional failure scenarios could improve test coverage.

10. AI Assistance and Individual Contributions

AI assistance was used in preparing initial project materials, troubleshooting and drafting technical documentation.

Shared testing results are reported as team-level evidence. Individual contributions and code reviews should be recorded accurately through GitHub commits and pull requests.

Existing shared code should not be presented as independently authored work.
