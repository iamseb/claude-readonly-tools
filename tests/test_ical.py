import json
import pytest
from unittest.mock import MagicMock
from calendar_mcp.ical import run_ical, IcalError, apply_denylist, apply_redaction


def _mock_run(stdout="[]", returncode=0, stderr=""):
    mock = MagicMock()
    mock.returncode = returncode
    mock.stdout = stdout
    mock.stderr = stderr
    return mock


def test_run_ical_returns_parsed_json(mocker):
    data = [{"id": "abc", "title": "Meeting"}]
    mocker.patch("subprocess.run", return_value=_mock_run(stdout=json.dumps(data)))
    result = run_ical("ical", ["list", "-o", "json"])
    assert result == data


def test_run_ical_nonzero_exit_raises(mocker):
    mocker.patch("subprocess.run", return_value=_mock_run(returncode=1, stderr="permission denied"))
    with pytest.raises(IcalError, match="permission denied"):
        run_ical("ical", ["list", "-o", "json"])


def test_run_ical_bad_json_raises(mocker):
    mocker.patch("subprocess.run", return_value=_mock_run(stdout="not json"))
    with pytest.raises(IcalError, match="JSON parse error"):
        run_ical("ical", ["list", "-o", "json"])


def test_run_ical_passes_correct_args(mocker):
    mock_run = mocker.patch("subprocess.run", return_value=_mock_run(stdout="{}"))
    run_ical("/usr/local/bin/ical", ["show", "--id", "abc-123"])
    called_args = mock_run.call_args[0][0]
    assert called_args == ["/usr/local/bin/ical", "show", "--id", "abc-123"]


EVENTS = [
    {"id": "1", "title": "Standup", "calendar": "Work", "notes": "secret"},
    {"id": "2", "title": "Birthday", "calendar": "Birthdays", "notes": "surprise"},
    {"id": "3", "title": "Dentist", "calendar": "Personal", "notes": ""},
]


def test_apply_denylist_removes_excluded():
    result = apply_denylist(EVENTS, ["Birthdays"])
    assert len(result) == 2
    assert all(e["calendar"] != "Birthdays" for e in result)


def test_apply_denylist_empty_exclude_returns_all():
    result = apply_denylist(EVENTS, [])
    assert result == EVENTS


def test_apply_denylist_multiple_excluded():
    result = apply_denylist(EVENTS, ["Birthdays", "Work"])
    assert len(result) == 1
    assert result[0]["calendar"] == "Personal"


def test_apply_redaction_strips_notes():
    result = apply_redaction(EVENTS, redact=True)
    assert all("notes" not in e for e in result)


def test_apply_redaction_false_keeps_notes():
    result = apply_redaction(EVENTS, redact=False)
    assert all("notes" in e for e in result)


def test_apply_redaction_preserves_other_fields():
    result = apply_redaction(EVENTS, redact=True)
    assert result[0]["title"] == "Standup"
    assert result[0]["id"] == "1"


from calendar_mcp.ical import (
    args_get_calendars,
    args_list_events,
    args_get_today,
    args_get_upcoming,
    args_search_events,
    args_get_event,
    args_export_events,
)


def test_args_get_calendars():
    assert args_get_calendars() == ["calendars", "-o", "json"]


def test_args_list_events_required():
    args = args_list_events(from_date="2026-01-01", to_date="2026-01-31")
    assert args == ["list", "-f", "2026-01-01", "-t", "2026-01-31", "-o", "json"]


def test_args_list_events_all_options():
    args = args_list_events(
        from_date="2026-01-01",
        to_date="2026-01-31",
        calendar="Work",
        limit=10,
        search="standup",
    )
    assert "-c" in args and "Work" in args
    assert "-n" in args and "10" in args
    assert "-s" in args and "standup" in args


def test_args_get_today():
    assert args_get_today() == ["today", "-o", "json"]


def test_args_get_upcoming_default():
    assert args_get_upcoming() == ["upcoming", "--days", "7", "-o", "json"]


def test_args_get_upcoming_custom_days():
    assert args_get_upcoming(days=14) == ["upcoming", "--days", "14", "-o", "json"]


def test_args_search_events_required():
    args = args_search_events(query="dentist")
    assert args == ["search", "dentist", "-o", "json"]


def test_args_search_events_all_options():
    args = args_search_events(
        query="dentist",
        from_date="2026-01-01",
        to_date="2026-06-01",
        calendar="Personal",
        limit=5,
    )
    assert "dentist" in args
    assert "-f" in args and "2026-01-01" in args
    assert "-t" in args and "2026-06-01" in args
    assert "-c" in args and "Personal" in args
    assert "-n" in args and "5" in args


def test_args_get_event():
    args = args_get_event(event_id="abc-123")
    assert args == ["show", "--id", "abc-123", "-o", "json"]


def test_args_export_events():
    args = args_export_events(from_date="2026-01-01", to_date="2026-03-31")
    assert args == ["export", "-f", "2026-01-01", "-t", "2026-03-31", "--format", "json"]


from calendar_mcp.server import ensure_ical
import shutil


def test_ensure_ical_skips_if_found(mocker):
    mocker.patch("shutil.which", return_value="/usr/local/bin/ical")
    mock_run = mocker.patch("subprocess.run")
    ensure_ical("ical")
    mock_run.assert_not_called()


def test_ensure_ical_installs_if_missing(mocker):
    mocker.patch("shutil.which", return_value=None)
    mock_run = mocker.patch(
        "subprocess.run",
        return_value=_mock_run(returncode=0),
    )
    ensure_ical("ical")
    called_args = mock_run.call_args[0][0]
    assert any("curl" in arg for arg in called_args)


def test_ensure_ical_raises_on_install_failure(mocker):
    mocker.patch("shutil.which", return_value=None)
    mocker.patch(
        "subprocess.run",
        return_value=_mock_run(returncode=1, stderr="network error"),
    )
    with pytest.raises(RuntimeError, match="network error"):
        ensure_ical("ical")
