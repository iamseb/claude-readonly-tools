import os
from dataclasses import dataclass, field


@dataclass
class Config:
    ical_bin: str
    exclude_calendars: list[str]
    redact_notes: bool


def load_config() -> Config:
    exclude_raw = os.environ.get("ICAL_EXCLUDE_CALENDARS", "")
    exclude = [c.strip() for c in exclude_raw.split(",") if c.strip()]
    return Config(
        ical_bin=os.environ.get("ICAL_BIN", "ical"),
        exclude_calendars=exclude,
        redact_notes=os.environ.get("ICAL_REDACT_NOTES", "false").lower() == "true",
    )
