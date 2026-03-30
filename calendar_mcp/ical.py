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
