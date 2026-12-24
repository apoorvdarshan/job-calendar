"""Where the calendar keeps its data, and the optional settings in job-calendar.json beside it.

  ~/.job-calendar/job-calendar.json
    {"timezone": "Europe/Berlin",                 your computer's time zone when left out
     "limits": {"Work at a Startup": 5}}          applications a site allows per 7 days
"""
import datetime as dt
import json
import os
from pathlib import Path

HERE = Path(__file__).resolve().parent

DATA_DIR = Path(os.environ.get("JOB_CALENDAR_DATA") or Path.home() / ".job-calendar").expanduser()
JOBS = DATA_DIR / "jobs.jsonl"
LOGOS = Path(os.environ.get("JOB_CALENDAR_LOGOS") or                # company logos, copied here by add.py
             (HERE / "logos" if (HERE / "logos").is_dir() else DATA_DIR / "logos")).expanduser()


def settings():
    try:
        found = json.loads((DATA_DIR / "job-calendar.json").read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}
    return found if isinstance(found, dict) else {}


def now():
    """The time where you are, or in the time zone set in job-calendar.json."""
    name = settings().get("timezone")
    if name:
        from zoneinfo import ZoneInfo
        try:
            return dt.datetime.now(ZoneInfo(name))
        except (KeyError, ValueError, OSError):
            pass
    return dt.datetime.now().astimezone()
