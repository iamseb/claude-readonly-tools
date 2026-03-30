import os
import pytest
from calendar_mcp.config import load_config


def test_defaults(monkeypatch):
    monkeypatch.delenv("ICAL_BIN", raising=False)
    monkeypatch.delenv("ICAL_EXCLUDE_CALENDARS", raising=False)
    monkeypatch.delenv("ICAL_REDACT_NOTES", raising=False)
    cfg = load_config()
    assert cfg.ical_bin == "ical"
    assert cfg.exclude_calendars == []
    assert cfg.redact_notes is False


def test_ical_bin_override(monkeypatch):
    monkeypatch.setenv("ICAL_BIN", "/usr/local/bin/ical")
    cfg = load_config()
    assert cfg.ical_bin == "/usr/local/bin/ical"


def test_exclude_calendars_single(monkeypatch):
    monkeypatch.setenv("ICAL_EXCLUDE_CALENDARS", "Birthdays")
    cfg = load_config()
    assert cfg.exclude_calendars == ["Birthdays"]


def test_exclude_calendars_multiple(monkeypatch):
    monkeypatch.setenv("ICAL_EXCLUDE_CALENDARS", "Birthdays, Holidays, Work")
    cfg = load_config()
    assert cfg.exclude_calendars == ["Birthdays", "Holidays", "Work"]


def test_exclude_calendars_empty_string(monkeypatch):
    monkeypatch.setenv("ICAL_EXCLUDE_CALENDARS", "")
    cfg = load_config()
    assert cfg.exclude_calendars == []


def test_redact_notes_true(monkeypatch):
    monkeypatch.setenv("ICAL_REDACT_NOTES", "true")
    cfg = load_config()
    assert cfg.redact_notes is True


def test_redact_notes_false(monkeypatch):
    monkeypatch.setenv("ICAL_REDACT_NOTES", "false")
    cfg = load_config()
    assert cfg.redact_notes is False


def test_redact_notes_case_insensitive(monkeypatch):
    monkeypatch.setenv("ICAL_REDACT_NOTES", "TRUE")
    cfg = load_config()
    assert cfg.redact_notes is True
