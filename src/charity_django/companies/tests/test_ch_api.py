from types import SimpleNamespace
from unittest.mock import Mock, call, patch

import pytest
from requests import HTTPError

from charity_django.companies import ch_api


@pytest.fixture
def clock(monkeypatch):
    now = SimpleNamespace(seconds=0)

    def advance(seconds):
        now.seconds += seconds

    now.sleep = Mock(side_effect=advance)
    monkeypatch.setattr(ch_api, "monotonic", lambda: now.seconds, raising=False)
    monkeypatch.setattr(ch_api, "sleep", now.sleep, raising=False)
    yield now
    if hasattr(ch_api, "_request_times"):
        ch_api._request_times.cache_clear()


def test_rolling_window_shared_by_clients_with_the_same_key(clock):
    session = Mock()
    api = ch_api.CompaniesHouseAPI("shared", session)
    api.get_company("first")
    clock.seconds = 10
    for _ in range(599):
        api.get_company("next")
    ch_api.CompaniesHouseAPI("other", session).get_company("independent")
    clock.sleep.assert_not_called()

    clock.seconds = 299
    second = ch_api.CompaniesHouseAPI("shared", session)
    second.get_company("601")
    second.get_company("602")
    assert clock.sleep.call_args_list == [call(1), call(10)]
    assert session.get.call_count == 603


def test_filing_metadata_and_document_share_the_profile_limit(clock, monkeypatch):
    monkeypatch.setattr(ch_api, "_REQUEST_LIMIT", 3, raising=False)
    session = Mock()
    api = ch_api.CompaniesHouseAPI("documents", session)
    api.get_company("123")
    session.get.return_value.json.side_effect = [
        {"items": [{"type": "AA", "links": {"document_metadata": "metadata"}}]},
        {"links": {"document": "file"}},
    ]
    with patch.object(ch_api, "CompaniesHouseAccount") as account:
        account.return_value.links = {"document": "file"}
        account.return_value.has_ixbrl = True
        filing = next(api.get_accounts("123"))
    clock.sleep.assert_not_called()
    session.get.return_value.content = b"document"
    assert api.fetch_account_ixbrl(filing) == b"document"
    clock.sleep.assert_called_once_with(300)
    session.get.assert_called_with("file", headers={"Accept": "application/xhtml+xml"})


def test_failed_request_counts_and_errors_are_preserved(clock, monkeypatch):
    monkeypatch.setattr(ch_api, "_REQUEST_LIMIT", 1, raising=False)
    session = Mock()
    api = ch_api.CompaniesHouseAPI("errors", session)
    session.get.return_value.raise_for_status.side_effect = HTTPError("not found")
    with pytest.raises(HTTPError, match="not found"):
        api.get_company("missing")

    session.get.return_value.raise_for_status.side_effect = None
    api.get_company("123")
    clock.sleep.assert_called_once_with(300)
