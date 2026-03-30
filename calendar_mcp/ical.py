import json
import subprocess
from typing import Any


class IcalError(Exception):
    pass


def run_ical(bin_path: str, args: list[str]) -> Any:
    result = subprocess.run(
        [bin_path] + args,
        capture_output=True,
        text=True,
    )
    if result.returncode != 0:
        raise IcalError(result.stderr.strip() or f"ical exited with code {result.returncode}")
    try:
        return json.loads(result.stdout)
    except json.JSONDecodeError as e:
        raise IcalError(f"JSON parse error: {e}\nRaw output: {result.stdout[:200]}") from e


def apply_denylist(events: list[dict], exclude: list[str]) -> list[dict]:
    if not exclude:
        return events
    return [e for e in events if e.get("calendar") not in exclude]


def apply_redaction(events: list[dict], redact: bool) -> list[dict]:
    if not redact:
        return events
    return [{k: v for k, v in e.items() if k != "notes"} for e in events]


def args_get_calendars() -> list[str]:
    return ["calendars", "-o", "json"]


def args_list_events(
    from_date: str,
    to_date: str,
    calendar: str | None = None,
    limit: int | None = None,
    search: str | None = None,
) -> list[str]:
    args = ["list", "-f", from_date, "-t", to_date]
    if calendar:
        args += ["-c", calendar]
    if limit is not None:
        args += ["-n", str(limit)]
    if search:
        args += ["-s", search]
    args += ["-o", "json"]
    return args


def args_get_today() -> list[str]:
    return ["today", "-o", "json"]


def args_get_upcoming(days: int = 7) -> list[str]:
    return ["upcoming", "--days", str(days), "-o", "json"]


def args_search_events(
    query: str,
    from_date: str | None = None,
    to_date: str | None = None,
    calendar: str | None = None,
    limit: int | None = None,
) -> list[str]:
    args = ["search", query]
    if from_date:
        args += ["-f", from_date]
    if to_date:
        args += ["-t", to_date]
    if calendar:
        args += ["-c", calendar]
    if limit is not None:
        args += ["-n", str(limit)]
    args += ["-o", "json"]
    return args


def args_get_event(event_id: str) -> list[str]:
    return ["show", "--id", event_id, "-o", "json"]


def args_export_events(from_date: str, to_date: str) -> list[str]:
    return ["export", "-f", from_date, "-t", to_date, "--format", "json"]
