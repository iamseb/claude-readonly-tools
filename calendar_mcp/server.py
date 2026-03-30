import shutil
import subprocess
import sys

from mcp.server.fastmcp import FastMCP

from .config import load_config
from . import ical as ical_lib


def ensure_ical(bin_path: str) -> None:
    if shutil.which(bin_path) is not None:
        return
    print(f"ical not found, installing...", file=sys.stderr, flush=True)
    result = subprocess.run(
        ["bash", "-c", "curl -fsSL https://ical.sidv.dev/install | bash"],
        capture_output=True,
        text=True,
    )
    if result.returncode != 0:
        raise RuntimeError(
            f"Failed to install ical CLI:\n{result.stderr}\n{result.stdout}"
        )
    print("ical installed successfully.", file=sys.stderr, flush=True)


_cfg = load_config()
ensure_ical(_cfg.ical_bin)

mcp = FastMCP("apple-calendar")


def _filter(events: list[dict]) -> list[dict]:
    events = ical_lib.apply_denylist(events, _cfg.exclude_calendars)
    events = ical_lib.apply_redaction(events, _cfg.redact_notes)
    return events


@mcp.tool()
def get_calendars() -> list[dict]:
    """List all calendars visible in Apple Calendar, excluding any in the denylist."""
    calendars = ical_lib.run_ical(_cfg.ical_bin, ical_lib.args_get_calendars())
    return [c for c in calendars if c.get("title") not in _cfg.exclude_calendars]


@mcp.tool()
def list_events(
    from_date: str,
    to_date: str,
    calendar: str | None = None,
    limit: int | None = None,
    search: str | None = None,
) -> list[dict]:
    """List events in a date range. Dates accept natural language (e.g. 'today', 'next Monday') or ISO 8601."""
    events = ical_lib.run_ical(
        _cfg.ical_bin,
        ical_lib.args_list_events(from_date, to_date, calendar, limit, search),
    )
    return _filter(events)


@mcp.tool()
def get_today() -> list[dict]:
    """List all events scheduled for today."""
    events = ical_lib.run_ical(_cfg.ical_bin, ical_lib.args_get_today())
    return _filter(events)


@mcp.tool()
def get_upcoming(days: int = 7) -> list[dict]:
    """List events in the next N days (default: 7)."""
    events = ical_lib.run_ical(_cfg.ical_bin, ical_lib.args_get_upcoming(days))
    return _filter(events)


@mcp.tool()
def search_events(
    query: str,
    from_date: str | None = None,
    to_date: str | None = None,
    calendar: str | None = None,
    limit: int | None = None,
) -> list[dict]:
    """Search events by title, location, or notes. Optional date range and calendar filter."""
    events = ical_lib.run_ical(
        _cfg.ical_bin,
        ical_lib.args_search_events(query, from_date, to_date, calendar, limit),
    )
    return _filter(events)


@mcp.tool()
def get_event(event_id: str) -> dict:
    """Get full details for a single event by its ID."""
    event = ical_lib.run_ical(_cfg.ical_bin, ical_lib.args_get_event(event_id))
    if _cfg.redact_notes and isinstance(event, dict):
        event.pop("notes", None)
    return event


@mcp.tool()
def export_events(from_date: str, to_date: str) -> list[dict]:
    """Export all events in a date range as JSON."""
    events = ical_lib.run_ical(
        _cfg.ical_bin,
        ical_lib.args_export_events(from_date, to_date),
    )
    return _filter(events)


def main() -> None:
    mcp.run()


if __name__ == "__main__":
    main()
