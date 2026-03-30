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
