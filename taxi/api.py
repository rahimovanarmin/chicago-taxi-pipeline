import os
import time
import requests

URL = 'https://data.cityofchicago.org/resource/ajtu-isnz.json'


def fetch_page(start, end, offset=0, limit=5000, cursor=None):
    """Read a deterministic page within a fixed, half-open date range."""
    params = {'$where': f"trip_start_timestamp >= '{start}' AND trip_start_timestamp < '{end}'",
              '$order': 'trip_start_timestamp, trip_id', '$limit': limit, '$offset': offset}
    if cursor:
        ts, trip_id = (str(v).replace("'", "''") for v in cursor)
        params['$where'] += (f" AND (trip_start_timestamp > '{ts}' OR "
                             f"(trip_start_timestamp = '{ts}' AND trip_id > '{trip_id}'))")
        params.pop('$offset')
    headers = {'X-App-Token': os.environ['SOCRATA_TOKEN']} if os.getenv('SOCRATA_TOKEN') else {}
    for attempt in range(6):
        try:
            response = requests.get(URL, params=params, headers=headers, timeout=60)
            if response.status_code == 429 or response.status_code >= 500:
                delay = response.headers.get('Retry-After', '')
                time.sleep(int(delay) if delay.isdigit() else 2 ** attempt)
                continue
            response.raise_for_status()
            rows = response.json()
            if not isinstance(rows, list):
                raise ValueError('Unexpected API response structure')
            check_contract(rows)
            return rows
        except (requests.Timeout, requests.ConnectionError):
            time.sleep(2 ** attempt)
    raise RuntimeError('API retries exhausted')


def check_contract(rows):
    """Fail on missing cursor columns or a batch-wide required field disappearance."""
    if not rows:
        return
    if any(not isinstance(r, dict) or not r.get('trip_id') or not r.get('trip_start_timestamp') for r in rows):
        raise ValueError('API cursor contract violated; cannot safely advance')
    if not any('trip_end_timestamp' in r for r in rows):
        raise ValueError('API contract changed: trip_end_timestamp missing from entire page')
    keys = [(r['trip_start_timestamp'], r['trip_id']) for r in rows]
    if keys != sorted(set(keys)):
        raise ValueError('API cursor ordering or uniqueness violated')
