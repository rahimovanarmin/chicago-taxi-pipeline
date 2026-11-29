"""Run only against a disposable PostgreSQL database, never production."""
import os
import pytest

pytestmark = pytest.mark.skipif(not os.getenv('TEST_DATABASE_URL'), reason='Disposable test DB required')


def test_publish_resume_and_quality_gate(monkeypatch):
    import psycopg
    from taxi.pipeline import run
    url = os.environ['TEST_DATABASE_URL']
    monkeypatch.setenv('DATABASE_URL', url)
    monkeypatch.setenv('MAX_INVALID_RATE', '0.05')
    with psycopg.connect(url) as conn:
        assert conn.execute('SELECT current_database()').fetchone()[0] == 'taxi_test'
        conn.execute('DROP SCHEMA IF EXISTS gold, silver, bronze, ops CASCADE')
    rows = [{'trip_id': 'a', 'taxi_id': 'taxi1', 'company': 'A',
             'trip_start_timestamp': '2024-01-01T00:00:00',
             'trip_end_timestamp': '2024-01-01T00:15:00'},
            {'trip_id': 'b', 'taxi_id': 'taxi1', 'company': 'B',
             'trip_start_timestamp': '2024-01-02T00:00:00',
             'trip_end_timestamp': '2024-01-02T00:15:00'}]
    rows.append(dict(rows[0], trip_id='c', company='Z'))
    monkeypatch.setattr('taxi.ingestion.fetch_page', lambda *a, **k: rows)
    run('2024-01-01', '2024-01-03')
    run('2024-01-01', '2024-01-03')
    with psycopg.connect(url) as conn:
        assert conn.execute('SELECT count(*) FROM gold.fact_trip').fetchone()[0] == 3
        assert conn.execute('SELECT count(*) FROM gold.dim_taxi WHERE valid_to IS NOT NULL').fetchone()[0] == 1
        assert conn.execute("SELECT reported_company,company_conflict FROM gold.fact_trip WHERE trip_id='c'").fetchone() == ('Z', True)
        assert conn.execute('SELECT count(*) FROM gold.fact_trip WHERE company_conflict').fetchone()[0] == 1
    bad = dict(rows[0], trip_id='bad', trip_start_timestamp='2024-01-03T00:00:00', trip_end_timestamp='bad')
    monkeypatch.setattr('taxi.ingestion.fetch_page', lambda *a, **k: [bad])
    with pytest.raises(ValueError, match='Quality gate'):
        run('2024-01-03', '2024-01-04')
    with psycopg.connect(url) as conn:
        assert conn.execute('SELECT count(*) FROM gold.fact_trip').fetchone()[0] == 3
        assert conn.execute('SELECT count(*) FROM bronze.quarantine').fetchone()[0] == 1
        assert conn.execute("SELECT count(*) FROM ops.runs WHERE status='failed'").fetchone()[0] == 1
