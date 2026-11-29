# Member 1 - Data Ingestion and Quality

## 1. Responsibilities

- API integration and pagination
- Retry and rate-limit handling
- Resumable data ingestion
- Data validation and cleaning
- Bronze and Silver database schemas
- Invalid record quarantine
- API and validation unit testing

## 2. Module Overview

| File | Purpose |
|---|---|
| `taxi/api.py` | API requests, keyset pagination and retry handling |
| `taxi/ingestion.py` | Raw data ingestion, checkpoints and staging |
| `taxi/validation.py` | Data validation and type conversion |
| `sql/01_ingestion.sql` | Bronze and Silver database schemas |
| `tests/test_api.py` | API unit tests |
| `tests/test_validation.py` | Data validation unit tests |

## 3. API Integration

The pipeline retrieves Chicago Taxi Trips records through the Socrata API.

Keyset pagination uses `trip_start_timestamp` and `trip_id` to provide deterministic ordering and support resumable ingestion.

The API client handles temporary network failures, HTTP 429 responses and server errors using retry logic and exponential backoff. API credentials are retrieved from environment variables.

## 4. Resumable Ingestion

Raw records are stored in the Bronze layer as JSONB objects.

Each page and its corresponding checkpoint are committed within the same database transaction. If ingestion is interrupted, processing resumes from the last successfully committed record.

Primary keys and conflict handling prevent duplicate raw records within the same batch.

## 5. Data Validation

The validation module checks:

- Required trip identifiers
- Valid start and end timestamps
- Chronological consistency
- Non-negative financial and trip measurements
- Valid community area codes
- Missing optional fields

Invalid records are stored in the quarantine table together with their original payload and rejection reason.

Valid records are transferred to a temporary staging table using PostgreSQL COPY for efficient bulk processing.

## 6. Testing Results

| Test Category | Tests | Passed |
|---|---:|---:|
| API unit tests | 3 | 3 |
| Validation unit tests | 3 | 3 |
| Total | 6 | 6 |

The combined unit test execution completed successfully in Docker using Python 3.12.16.

**Execution time:** 0.30 seconds.

These unit tests verify API contract checks, keyset pagination, missing identifiers, negative fares and missing optional fields.

## 7. Known Limitations

- The source API may change during ingestion.
- HTTP-date Retry-After headers are not currently supported.
- Database-level validation constraints could provide additional protection.
- Additional tests are needed for retry failures, timestamp edge cases and community area boundaries.
- Unit tests alone do not establish end-to-end pipeline correctness.

## 8. AI Assistance and Verification

AI assistance was used for code explanation, troubleshooting and documentation drafting. The existing modules were reviewed, and unit tests were executed in Docker to verify their behaviour.

AI-assisted code and independently authored contributions should be distinguished in the individual contribution record.


## 9. Integration Test Results

The complete test suite was executed successfully
using a disposable PostgreSQL database named `taxi_test`.

- API unit tests: 3/3 passed
- Validation unit tests: 3/3 passed
- Integration tests: 1/1 passed
- Overall result: 7/7 passed
- Execution time: 1.43 seconds

The integration test verified idempotency, SCD Type 2,
company conflict handling, quarantine, quality gate
enforcement and failed-run tracking.