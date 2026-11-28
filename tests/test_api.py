import pytest
from taxi.api import check_contract, fetch_page


def test_contract_rejects_missing_cursor():
    with pytest.raises(ValueError, match='cursor'):
        check_contract([{'trip_end_timestamp': '2024-01-01'}])


def test_contract_rejects_missing_end_column():
    with pytest.raises(ValueError, match='contract'):
        check_contract([{'trip_id': 'a', 'trip_start_timestamp': '2024-01-01'}])


def test_keyset_request(monkeypatch):
    class Response:
        status_code = 200
        def raise_for_status(self): pass
        def json(self): return []
    def get(url, **kwargs):
        assert '$offset' not in kwargs['params']
        assert "trip_id > 'abc'" in kwargs['params']['$where']
        return Response()
    monkeypatch.setattr('taxi.api.requests.get', get)
    assert fetch_page('2024-01-01', '2024-01-03', cursor=('2024-01-01T00:00:00', 'abc')) == []
