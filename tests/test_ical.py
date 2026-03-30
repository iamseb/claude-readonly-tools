import json
import pytest
from unittest.mock import patch, MagicMock
from calendar_mcp.ical import run_ical, IcalError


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
