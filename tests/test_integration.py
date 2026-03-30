"""
Integration tests — run manually with:
    pytest tests/test_integration.py -v -m integration

Requires: ical CLI installed, Apple Calendar permissions granted.
"""
import pytest
from calendar_mcp.config import load_config
from calendar_mcp import ical as ical_lib


@pytest.fixture
def cfg():
    return load_config()


@pytest.mark.integration
def test_get_calendars_returns_list(cfg):
    result = ical_lib.run_ical(cfg.ical_bin, ical_lib.args_get_calendars())
    assert isinstance(result, list)
    assert len(result) > 0
    assert "title" in result[0]


@pytest.mark.integration
def test_get_today_returns_list(cfg):
    result = ical_lib.run_ical(cfg.ical_bin, ical_lib.args_get_today())
    assert isinstance(result, list)


@pytest.mark.integration
def test_get_upcoming_returns_list(cfg):
    result = ical_lib.run_ical(cfg.ical_bin, ical_lib.args_get_upcoming(days=7))
    assert isinstance(result, list)


@pytest.mark.integration
def test_list_events_returns_list(cfg):
    result = ical_lib.run_ical(
        cfg.ical_bin,
        ical_lib.args_list_events(from_date="today", to_date="in 7 days"),
    )
    assert isinstance(result, list)


@pytest.mark.integration
def test_search_events_returns_list(cfg):
    result = ical_lib.run_ical(
        cfg.ical_bin,
        ical_lib.args_search_events(query="meeting"),
    )
    assert isinstance(result, list)


@pytest.mark.integration
def test_export_events_returns_list(cfg):
    result = ical_lib.run_ical(
        cfg.ical_bin,
        ical_lib.args_export_events(from_date="today", to_date="in 7 days"),
    )
    assert isinstance(result, list)
