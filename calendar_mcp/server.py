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
