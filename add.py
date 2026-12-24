"""add.py '<json>' [...]  or  add.py --file items.jsonl

Adds or updates job applications, founder messages and queued drafts in jobs.jsonl
(the calendar at http://localhost:6565 reads it). An item is matched by company + role + channel, so running this
again updates it instead of duplicating it; fields you leave out keep their old value.

Required: date (YYYY-MM-DD) and company.
Useful: role, kind (application | outreach), channel (Work at a Startup, Company site, Email, LinkedIn, X, ...),
status (queued | applied | sent | replied | interview | offer | rejected | no response | withdrawn), url, location,
pay, process, contact, message (the exact text sent or drafted), followup (YYYY-MM-DD), notes, time (HH:MM, your time).

Logos: give `logo` (an image URL or a local file) or `site` (the company's website, whose icon is used). The image is
copied once into logos/, named after the company, and every item of that company shows it.
`add.py --logos` fetches logos for items that have `logo` or `site` but no image yet.
"""
import json
import re
import sys
from pathlib import Path
from urllib.parse import urljoin
from urllib.request import Request, urlopen

try:
    from . import config      # installed with pip or uv
except ImportError:
    import config             # run from a checkout

PATH, LOGOS = config.JOBS, config.LOGOS
STATUSES = {"queued", "applied", "sent", "replied", "interview", "offer", "rejected", "no response", "withdrawn"}

KINDS = {"image/png": ".png", "image/jpeg": ".jpg", "image/svg+xml": ".svg", "image/webp": ".webp", "image/gif": ".gif",
         "image/x-icon": ".ico", "image/vnd.microsoft.icon": ".ico"}


def slug(company):
    return re.sub(r"[^a-z0-9]+", "-", str(company).lower()).strip("-") or "company"


def fetch(url):
    with urlopen(Request(url, headers={"User-Agent": "Mozilla/5.0"}), timeout=12) as response:
        return response.read(3_000_000), response.headers.get_content_type(), response.url


def site_icon(site):
    """The best icon a website declares: apple-touch-icon first, then the largest rel=icon, then /favicon.ico."""
    html, _, final = fetch(site)
    found = []
    for tag in re.findall(r"<link\b[^>]*>", html.decode("utf-8", "replace"), re.I):
        rel = re.search(r"rel=[\"']?([^\"'>]+)", tag, re.I)
        href = re.search(r"href=[\"']?([^\"' >]+)", tag, re.I)
        if not rel or not href or "icon" not in rel.group(1).lower():
            continue
        size = re.search(r"sizes=[\"']?(\d+)", tag, re.I)
        rank = (2 if "apple" in rel.group(1).lower() else 1, int(size.group(1)) if size else 0)
        found.append((rank, urljoin(final, href.group(1).replace("&amp;", "&"))))
    return [u for _, u in sorted(found, reverse=True)] + [urljoin(final, "/favicon.ico")]


def logo(item):
    """Copy the company's logo into logos/ once. Returns the file name, or None when there is nothing to use."""
    LOGOS.mkdir(parents=True, exist_ok=True)
    name = slug(item["company"])
    have = next((f.name for f in LOGOS.glob(name + ".*")), None)
    if have:
        return have
    source = item.get("logo")
    try:
        if source and not re.match(r"https?://", source):
            path = Path(source).expanduser()
            if path.is_file() and path.suffix.lower() in set(KINDS.values()):
                target = LOGOS / (name + path.suffix.lower())
                target.write_bytes(path.read_bytes())
                return target.name
            return None
        for url in ([source] if source else site_icon(item["site"]) if item.get("site") else []):
            try:
                data, kind, _ = fetch(url)
            except OSError:
                continue
            ext = KINDS.get(kind) or (".svg" if data.lstrip()[:5] in (b"<svg ", b"<?xml") else None)
            if ext and len(data) > 100:
                (LOGOS / (name + ext)).write_bytes(data)
                return name + ext
    except (OSError, ValueError):
        pass
    return None


def key(i):
    return (i.get("company"), i.get("role"), i.get("channel"))


def main(args=None):
    args = sys.argv[1:] if args is None else args
    if not args or args[0] in ("-h", "--help"):
        print(__doc__.strip())
        return
    if "--logos" in args:
        old = [json.loads(l) for l in PATH.read_text().splitlines() if l.strip() and not l.startswith("#")] if PATH.exists() else []
        got = {i["company"]: logo(i) for i in old if i.get("logo") or i.get("site")}
        print("\n".join(f"{c}: {f or 'no logo found'}" for c, f in sorted(got.items())))
        return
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
        if item.get("logo") or item.get("site"):
            logo(by_key[key(item)])
    merged = sorted(by_key.values(), key=lambda i: (i["date"], i.get("time", ""), i["company"]))
    PATH.parent.mkdir(parents=True, exist_ok=True)
    PATH.write_text("\n".join(json.dumps(i, ensure_ascii=False) for i in merged) + "\n")
    print(f"{len(new)} added or updated; {len(merged)} in the calendar")


if __name__ == "__main__":
    main()
