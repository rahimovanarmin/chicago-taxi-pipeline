from datetime import datetime
from decimal import Decimal, InvalidOperation


def validate(row):
    """Return a typed record or raise a reason suitable for quarantine."""
    if not isinstance(row, dict) or not row.get('trip_id'):
        raise ValueError('Missing trip identifier')
    result = {'trip_id': str(row['trip_id'])}
    for key in ('trip_start_timestamp', 'trip_end_timestamp'):
        try:
            result[key] = datetime.fromisoformat(row[key])
        except (KeyError, TypeError, ValueError) as exc:
            raise ValueError(f'Invalid {key}') from exc
    if result['trip_end_timestamp'] < result['trip_start_timestamp']:
        raise ValueError('End precedes start')
    for key in ('trip_miles', 'trip_seconds', 'fare', 'tips', 'trip_total'):
        try:
            value = Decimal(str(row[key])) if row.get(key) not in (None, '') else None
            if value is not None and (not value.is_finite() or value < 0):
                raise ValueError(f'Invalid {key}')
            result[key] = value
        except InvalidOperation as exc:
            raise ValueError(f'Invalid {key}') from exc
    for key in ('taxi_id', 'company', 'payment_type'):
        result[key] = str(row.get(key) or 'Unknown').strip() or 'Unknown'
    for key in ('pickup_community_area', 'dropoff_community_area'):
        try:
            value = int(row[key]) if row.get(key) not in (None, '') else None
        except (TypeError, ValueError) as exc:
            raise ValueError(f'Invalid {key}') from exc
        if value is not None and not 1 <= value <= 77:
            raise ValueError(f'Invalid {key}')
        result[key] = value
    return result
