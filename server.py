"""Job calendar: every job application, founder message and queued draft, by day, at http://localhost:6565

Data: ~/.job-calendar/jobs.jsonl (see config.py), one JSON object per application or message (the format agents write).
It is read again whenever it has changed. The page never applies or sends anything. It can only change an item's
status, follow-up date and notes, which it writes back to that file.
"""
import datetime as dt
import hashlib
import json
import mimetypes
import os
import re
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlsplit

try:
    from . import add, config      # installed with pip or uv
except ImportError:
    import add                     # run from a checkout
    import config

JOBS, LOGOS = config.JOBS, config.LOGOS
PORT = int(os.environ.get("JOB_CALENDAR_PORT", "6565"))
HERE = Path(__file__).resolve().parent
PAGE = HERE / "page.html"
ICONS = HERE / "icons"     # logo.png, favicon.png and p-<channel>.svg marks
LOGO_TYPES = {".png", ".jpg", ".svg", ".webp", ".gif", ".ico"}
STATUSES = ["queued", "applied", "sent", "replied", "moving forward", "task", "interview", "offer", "rejected", "no response", "withdrawn"]
KEEP = "private, max-age=31536000, immutable"   # for addresses that change when the file does, so the browser asks once
SHRINKING = threading.Semaphore(2)               # small logos made at the same time
WAITING = {"applied", "sent"}                    # out there, no answer yet
LIMITS = {"Work at a Startup": 5}                # applications per 7 days, as the site reported them; config.py can change it
KEY = ("company", "role", "channel")


def item_id(item):
    return hashlib.sha1("|".join(str(item.get(k) or "") for k in KEY).encode()).hexdigest()[:16]


def slug(company):
    return re.sub(r"[^a-z0-9]+", "-", str(company).lower()).strip("-") or "company"


def load():
    out = []
    if JOBS.exists():
        for line in JOBS.read_text().splitlines():
            line = line.strip()
            if not line or line.startswith("#"):
                continue
            try:
                item = json.loads(line)
            except ValueError:
                continue
            if item.get("date") and item.get("company"):
                out.append(item)
    return out


def save(items):
    items.sort(key=lambda i: (i["date"], i.get("time", ""), i["company"]))
    JOBS.parent.mkdir(parents=True, exist_ok=True)
    tmp = JOBS.with_suffix(".jsonl.tmp")
    tmp.write_text("\n".join(json.dumps(i, ensure_ascii=False) for i in items) + "\n")
    tmp.replace(JOBS)


def payload():
    items = load()
    today = config.now().date()
    logos = {f.stem: f"{f.name}?v={f.stat().st_mtime_ns}" for f in LOGOS.glob("*") if f.suffix in LOGO_TYPES} if LOGOS.is_dir() else {}
    marks = {f.stem[2:]: re.sub(r"\s+", " ", f.read_text()) for f in ICONS.glob("p-*.svg")}
    for i in items:
        if slug(i["company"]) in logos:
            i["logoUrl"] = "/logos/" + logos[slug(i["company"])]
        i["id"] = item_id(i)
        i.setdefault("kind", "application")
        i.setdefault("status", "applied")
        i.setdefault("channel", "")
        sent = dt.date.fromisoformat(i["date"])
        i["days"] = (today - sent).days
        i["followupDue"] = bool(i.get("followup")) and i["followup"] <= today.isoformat() and i["status"] in WAITING
    limits = []
    for channel, cap in config.settings().get("limits", LIMITS).items():
        window = today - dt.timedelta(days=6)
        used = sorted(i["date"] for i in items if i["channel"] == channel and i["kind"] == "application"
                      and i["status"] != "queued" and i["date"] >= window.isoformat())
        frees = (dt.date.fromisoformat(used[0]) + dt.timedelta(days=7)).isoformat() if len(used) >= cap else None
        limits.append(dict(channel=channel, cap=cap, used=len(used), frees=frees))
    items.sort(key=lambda i: (i["date"], i.get("time", ""), i["company"]))
    return dict(items=items, today=today.isoformat(), statuses=STATUSES, limits=limits, marks=marks,
                zone=config.now().tzname(), stamp=changed())


def changed():
    """When the list last changed, as the page shows it."""
    try:
        return dt.datetime.fromtimestamp(JOBS.stat().st_mtime, config.now().tzinfo).strftime("%d %b %H:%M %Z")
    except OSError:
        return ""


ready = (None, b"")   # the last answer, and what the files were like when it was made


def answer():
    """(tag, JSON) for the page. It is made again only when a file or the day has changed."""
    global ready
    state = [config.now().date().isoformat()]
    for path in (JOBS, LOGOS, config.DATA_DIR / "job-calendar.json"):
        try:
            found = path.stat()
            state.append((found.st_mtime_ns, found.st_size))
        except OSError:
            state.append(None)
    tag = '"' + hashlib.sha1(repr(state).encode()).hexdigest()[:16] + '"'
    if ready[0] != tag:
        ready = (tag, json.dumps(payload(), ensure_ascii=False).encode())
    return ready


def update(body):
    """Change status, follow-up date or notes of one item. Returns an error string, or None."""
    items = load()
    target = next((i for i in items if item_id(i) == body.get("id")), None)
    if target is None:
        return "No such item"
    if "status" in body:
        if body["status"] not in STATUSES:
            return "Unknown status"
        if body["status"] != target.get("status"):
            target.setdefault("history", []).append(
                dict(at=config.now().strftime("%Y-%m-%d %H:%M"), status=body["status"], was=target.get("status")))
            target["status"] = body["status"]
    if "followup" in body:
        value = str(body["followup"] or "")
        if value:
            try:
                dt.date.fromisoformat(value)
            except ValueError:
                return "Follow-up must be a date"
            target["followup"] = value
        else:
            target.pop("followup", None)
    if "notes" in body:
        target["notes"] = str(body["notes"])[:4000]
    save(items)
    return None


class Handler(BaseHTTPRequestHandler):
    def reply(self, code, body, kind="application/json", cache="no-store", tag=None):
        data = body if isinstance(body, bytes) else json.dumps(body, ensure_ascii=False).encode()
        self.send_response(code)
        self.send_header("Content-Type", kind + "; charset=utf-8")
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Cache-Control", cache)
        if tag:
            self.send_header("ETag", tag)
        self.end_headers()
        self.wfile.write(data)

    def local(self):
        """Only this page may write: the request must come from this origin, on this machine."""
        host = (self.headers.get("Host") or "").split(":")[0]
        origin = self.headers.get("Origin")
        return host in ("localhost", "127.0.0.1") and (not origin or urlsplit(origin).hostname in ("localhost", "127.0.0.1"))

    def do_GET(self):
        path = urlsplit(self.path).path
        if not self.local():
            return self.reply(403, dict(error="local only"))
        if path == "/":
            tag, items = answer()
            first = b"[" + json.dumps(tag).encode() + b", " + items.replace(b"</", b"<\\/") + b"]"
            return self.reply(200, PAGE.read_bytes().replace(b"/*DATA*/null", first), "text/html")
        if path == "/api/items":
            tag, items = answer()
            if self.headers.get("If-None-Match") == tag:   # nothing has changed: the page keeps what it has
                self.send_response(304)
                return self.end_headers()
            return self.reply(200, items, tag=tag)
        if path in ("/logo.png", "/favicon.png", "/favicon.ico"):
            return self.reply(200, (ICONS / ("logo.png" if path == "/logo.png" else "favicon.png")).read_bytes(), "image/png", "max-age=86400")
        if path.startswith("/logos/"):
            file = LOGOS / Path(path).name          # the name only, so nothing outside logos/ can be read
            if file.is_file() and file.suffix in LOGO_TYPES:
                with SHRINKING:
                    file = add.small(file.name) or file
                kind = "image/x-icon" if file.suffix == ".ico" else mimetypes.guess_type(file.name)[0] or "application/octet-stream"
                self.send_response(200)
                self.send_header("Content-Type", kind)
                self.send_header("Content-Length", str(file.stat().st_size))
                self.send_header("Cache-Control", KEEP if urlsplit(self.path).query else "no-store")
                self.send_header("Content-Security-Policy", "default-src 'none'; style-src 'unsafe-inline'")
                self.send_header("X-Content-Type-Options", "nosniff")
                self.end_headers()
                return self.wfile.write(file.read_bytes())
        self.reply(404, dict(error="not found"))

    def do_POST(self):
        if not self.local() or self.headers.get("Content-Type", "").split(";")[0] != "application/json":
            return self.reply(403, dict(error="local only"))
        if urlsplit(self.path).path != "/api/update":
            return self.reply(404, dict(error="not found"))
        try:
            body = json.loads(self.rfile.read(min(int(self.headers.get("Content-Length") or 0), 65536)))
        except ValueError:
            return self.reply(400, dict(error="bad JSON"))
        error = update(body if isinstance(body, dict) else {})
        if error:
            return self.reply(400, dict(error=error))
        tag, items = answer()
        self.reply(200, items, tag=tag)

    def log_message(self, *args):
        pass


def main():
    print(f"Job calendar at http://localhost:{PORT} (data: {JOBS})", flush=True)
    try:
        ThreadingHTTPServer(("127.0.0.1", PORT), Handler).serve_forever()
    except KeyboardInterrupt:
        pass


if __name__ == "__main__":
    main()
