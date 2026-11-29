import argparse
import os
import time
from datetime import date, timedelta
from pathlib import Path
import psycopg
from .ingestion import ingest, stage
from .loading import publish


def connect():
    for attempt in range(12):
        try:
            return psycopg.connect(os.environ['DATABASE_URL'])
        except psycopg.OperationalError:
            time.sleep(min(2 ** attempt, 15))
    raise RuntimeError('Database unavailable')


def run(start, end, refresh=False):
    batch = f'{start}/{end}'
    with connect() as conn:
        conn.execute('SELECT pg_advisory_lock(2026)')
        for name in ('01_ingestion.sql','02_gold.sql','03_runs.sql'):
            conn.execute((Path('sql') / name).read_text())
        conn.execute("UPDATE ops.runs SET status='interrupted',finished_at=now() WHERE status='running'")
        run_id = conn.execute("INSERT INTO ops.runs(batch_id,status) VALUES (%s,'running') RETURNING run_id", (batch,)).fetchone()[0]
        if refresh and conn.execute("SELECT complete FROM bronze.checkpoints WHERE batch_id=%s", (batch,)).fetchone() == (True,):
            for table in ('pages','quarantine','checkpoints'):
                conn.execute(f'DELETE FROM bronze.{table} WHERE batch_id=%s', (batch,))
        conn.commit()
        try:
            ingest(conn,batch,start,end)
            total, invalid = stage(conn,batch)
            conn.execute('UPDATE ops.runs SET total=%s,invalid=%s WHERE run_id=%s',(total,invalid,run_id))
            conn.commit()
            threshold = float(os.getenv('MAX_INVALID_RATE','0.05'))
            if not 0 <= threshold <= 1:
                raise ValueError('MAX_INVALID_RATE must be between 0 and 1')
            if total and invalid / total > threshold:
                raise ValueError('Quality gate failed')
            publish(conn)
            conn.execute("UPDATE ops.runs SET status='success',finished_at=now() WHERE run_id=%s", (run_id,))
            conn.commit()
        except Exception as exc:
            conn.rollback()
            conn.execute("UPDATE ops.runs SET status='failed',finished_at=now(),error=%s WHERE run_id=%s", (str(exc),run_id))
            conn.commit()
            raise


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--start',type=date.fromisoformat)
    parser.add_argument('--end',type=date.fromisoformat)
    parser.add_argument('--refresh',action='store_true')
    args=parser.parse_args()
    if bool(args.start) != bool(args.end):
        parser.error('Supply both dates or neither')
    end=args.end or date.today()
    start=args.start or end-timedelta(days=30)
    if start >= end:
        parser.error('Start must precede end')
    run(start.isoformat(),end.isoformat(),args.refresh or args.start is None)
    print(f'Successful batch: {start}/{end}', flush=True)


if __name__ == '__main__':
    main()
