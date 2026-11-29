import pytest
from taxi.validation import validate


def test_missing_identifier():
    with pytest.raises(ValueError, match='identifier'):
        validate({})


def test_negative_fare():
    row = {'trip_id': 'x', 'trip_start_timestamp': '2024-01-01T00:00:00',
           'trip_end_timestamp': '2024-01-01T00:15:00', 'fare': '-1'}
    with pytest.raises(ValueError, match='fare'):
        validate(row)


def test_missing_optional_fields():
    row = {'trip_id': 'x', 'trip_start_timestamp': '2024-01-01T00:00:00',
           'trip_end_timestamp': '2024-01-01T00:15:00'}
    assert validate(row)['fare'] is None
