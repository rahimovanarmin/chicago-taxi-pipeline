from psycopg.types.json import Jsonb
from .api import fetch_page
from .validation import validate


def ingest(conn, batch, start, end, limit=5000):
    conn.execute('INSERT INTO bronze.checkpoints(batch_id) VALUES (%s) ON CONFLICT DO NOTHING', (batch,))
    conn.commit()
    while True:
        offset, complete = conn.execute('SELECT next_offset, complete FROM bronze.checkpoints WHERE batch_id=%s', (batch,)).fetchone()
        if complete:
            conn.commit()
            return
        cursor = None
        if offset:
            last = conn.execute("SELECT payload FROM bronze.pages WHERE batch_id=%s ORDER BY page_offset DESC,row_index DESC LIMIT 1", (batch,)).fetchone()
            if not last:
                raise RuntimeError('Checkpoint has no corresponding raw record')
            cursor = (last[0]['trip_start_timestamp'], last[0]['trip_id'])
        rows = fetch_page(start, end, limit=limit, cursor=cursor)
        if cursor and rows and (rows[0]['trip_start_timestamp'], rows[0]['trip_id']) <= cursor:
            raise RuntimeError('API cursor did not advance')
        with conn.cursor() as cur:
            cur.executemany('INSERT INTO bronze.pages VALUES (%s,%s,%s,%s) ON CONFLICT DO NOTHING',
                            [(batch, offset, i, Jsonb(row)) for i, row in enumerate(rows)])
        conn.execute('UPDATE bronze.checkpoints SET next_offset=%s, complete=%s WHERE batch_id=%s',
                     (offset + len(rows), len(rows) < limit, batch))
        conn.commit()  # Page and checkpoint become durable together.


def stage(conn, batch):
    conn.execute('CREATE TEMP TABLE staged (LIKE silver.trips INCLUDING DEFAULTS) ON COMMIT PRESERVE ROWS')
    invalid = total = 0
    columns = ('trip_id','trip_start_timestamp','trip_end_timestamp','trip_miles',
               'trip_seconds','fare','tips','trip_total','taxi_id','company',
               'payment_type','pickup_community_area','dropoff_community_area')
    with conn.cursor(name='raw_stream') as cur, conn.cursor() as out:
        cur.execute('SELECT page_offset,row_index,payload FROM bronze.pages WHERE batch_id=%s', (batch,))
        while True:
            chunk = cur.fetchmany(5000)
            if not chunk:
                break
            rejected = []
            with out.copy('COPY staged (' + ','.join(columns) + ') FROM STDIN') as copy:
                for offset, index, row in chunk:
                    total += 1
                    try:
                        record = validate(row)
                    except ValueError as exc:
                        invalid += 1
                        rejected.append((batch, offset, index, Jsonb(row), str(exc)))
                        continue
                    copy.write_row(tuple(record[c] for c in columns))
            out.executemany('INSERT INTO bronze.quarantine VALUES (%s,%s,%s,%s,%s) ON CONFLICT DO NOTHING', rejected)
    conn.commit()  # Preserve quarantine even when the gate fails.
    return total, invalid
