"""add.py '<json>' [...]  or  add.py --file items.jsonl

Adds or updates job applications, founder messages and queued drafts in ~/private-outreach/jobs.jsonl
(the calendar at http://localhost:6565 reads it). An item is matched by company + role + channel, so running this
again updates it instead of duplicating it; fields you leave out keep their old value.

Required: date (YYYY-MM-DD, IST) and company.
Useful: role, kind (application | outreach), channel (Work at a Startup, Company site, Email, LinkedIn, X, ...),
status (queued | applied | sent | replied | interview | offer | rejected | no response | withdrawn), url, location,
pay, process, contact, message (the exact text sent or drafted), followup (YYYY-MM-DD), notes, time (HH:MM, IST).
"""
import json
import os
import sys
from pathlib import Path

PATH = Path(os.environ.get("JOB_CALENDAR_DATA", Path.home() / "private-outreach")).expanduser() / "jobs.jsonl"
STATUSES = {"queued", "applied", "sent", "replied", "interview", "offer", "rejected", "no response", "withdrawn"}


def key(i):
    return (i.get("company"), i.get("role"), i.get("channel"))


def main():
    args = sys.argv[1:]
    if "--file" in args:
        new = [json.loads(l) for l in Path(args[args.index("--file") + 1]).read_text().splitlines() if l.strip()]
    else:
        new = [json.loads(a) for a in args if a.startswith("{")]
    if not new:
        raise SystemExit(__doc__)
    old = [json.loads(l) for l in PATH.read_text().splitlines() if l.strip() and not l.startswith("#")] if PATH.exists() else []
    by_key = {key(i): i for i in old}
    for item in new:
        if not item.get("date") or not item.get("company"):
            raise SystemExit(f"date and company are required: {item}")
        item.setdefault("kind", "application")
        before = by_key.get(key(item))
        item.setdefault("status", before["status"] if before else ("sent" if item["kind"] == "outreach" else "applied"))
        if item["status"] not in STATUSES:
            raise SystemExit(f"status must be one of {sorted(STATUSES)}: {item}")
        if before and before.get("status") != item["status"]:
            item["history"] = before.get("history", []) + [dict(at=item["date"], status=item["status"], was=before.get("status"))]
        by_key[key(item)] = {**(before or {}), **item}
    merged = sorted(by_key.values(), key=lambda i: (i["date"], i.get("time", ""), i["company"]))
    PATH.parent.mkdir(exist_ok=True)
    PATH.write_text("\n".join(json.dumps(i, ensure_ascii=False) for i in merged) + "\n")
    print(f"{len(new)} added or updated; {len(merged)} in the calendar")


if __name__ == "__main__":
    main()
