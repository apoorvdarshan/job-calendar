"""demo.py: a made-up month of job applications at fictional companies, to try the calendar or take screenshots.

    python3 examples/demo.py
    JOB_CALENDAR_DATA=examples/.demo JOB_CALENDAR_LOGOS=examples/.demo/logos JOB_CALENDAR_PORT=6575 python3 server.py

Writes examples/.demo/jobs.jsonl and examples/.demo/logos/*.svg. Nothing here is a real company, person or message.
"""
import datetime as dt
import json
from pathlib import Path

OUT = Path(__file__).resolve().parent / ".demo"
TODAY = dt.date.today()
W, SITE, MAIL, LI, X, HN = "Work at a Startup", "Company site", "Email", "LinkedIn", "X", "Hacker News"

# company, colour, glyph (an SVG path on a 24 grid), what they make
COMPANIES = {
    "Larkfield": ("#2f6fed", "M6 16c2-6 4-9 6-9s4 3 6 9", "agents that reconcile invoices"),
    "Tidewater Labs": ("#0e9f8a", "M4 14c2-3 4-3 6 0s4 3 6 0 2-2 4-1", "an open-source runtime for coding agents"),
    "Pinecrest": ("#1f7a3d", "M12 5l6 13H6z", "AI scheduling for clinics"),
    "Northbeam Robotics": ("#e5484d", "M12 4v16M4 12h16", "warehouse robots"),
    "Quillon": ("#7a4be0", "M7 17L17 7M9 7h8v8", "an MCP gateway for teams"),
    "Harborline": ("#d97706", "M5 15h14M8 15V9l4-3 4 3v6", "freight tracking"),
    "Mossgrove": ("#4d7c0f", "M12 19V9m0 0c-3 0-5-2-5-4 3 0 5 2 5 4zm0 0c3 0 5-2 5-4-3 0-5 2-5 4z", "soil sensors for farms"),
    "Emberly": ("#ea580c", "M12 4c3 4 5 6 5 10a5 5 0 0 1-10 0c0-2 1-3 2-4 0 2 1 3 2 3 0-3-1-5 1-9z", "an AI video editor"),
    "Castellan": ("#334155", "M5 19V8l3 2 4-4 4 4 3-2v11z", "self-hosted auth"),
    "Juniper & Vale": ("#be185d", "M7 7h10M7 12h10M7 17h6", "contract review for small firms"),
    "Skyhook": ("#0284c7", "M12 4v9a4 4 0 1 1-4-4", "deploy previews for mobile apps"),
    "Fennimore": ("#a16207", "M6 18l6-12 6 12M8.5 14h7", "an agentic CRM"),
    "Orchard Nine": ("#dc2626", "M12 8c-4-3-7 0-7 4 0 4 3 7 7 7s7-3 7-7c0-4-3-7-7-4zm0 0c0-2 1-3 3-4", "evals for voice agents"),
    "Bluewillow": ("#2563eb", "M5 12a7 7 0 0 1 14 0M8 12a4 4 0 0 1 8 0M12 12v6", "a design tool for onboarding flows"),
}

# days ago, company, role, kind, channel, status, pay, process, followup in days from today (or None)
ROWS = [
    (24, "Castellan", "Product Engineer", "application", HN, "rejected", "$70K–$110K", "Call, take-home, team call", None),
    (22, "Harborline", "Full-Stack Engineer", "application", SITE, "no response", "$80K–$120K", "Not listed", None),
    (20, "Northbeam Robotics", "Software Engineer, Tools", "application", W, "rejected", "$90K–$130K", "Call, pairing session", None),
    (17, "Pinecrest", "Founding Engineer", "application", W, "interview", "$100K–$150K + equity", "Founder call, paid work trial", None),
    (17, "Pinecrest", "Founding Engineer", "outreach", LI, "replied", "", "", None),
    (15, "Juniper & Vale", "AI Engineer", "application", SITE, "applied", "$85K–$125K", "Call, take-home", -1),
    (13, "Emberly", "Mobile Engineer", "application", W, "moving forward", "$95K–$140K", "Portfolio walkthrough, paid trial", None),
    (12, "Skyhook", "Founder outreach", "outreach", X, "sent", "", "", -2),
    (10, "Quillon", "Founding Engineer", "application", SITE, "offer", "$120K–$160K + equity", "GitHub review, one-week paid trial", None),
    (9, "Mossgrove", "Software Engineer", "application", HN, "applied", "$60K–$90K", "Call, take-home", 2),
    (6, "Larkfield", "Product Engineer", "application", W, "applied", "$110K–$150K", "Founder call, take-home (AI encouraged)", 4),
    (6, "Tidewater Labs", "Software Engineer", "application", SITE, "applied", "$90K–$140K", "They look at GitHub first", 5),
    (5, "Fennimore", "Full-Stack Engineer", "application", W, "applied", "$80K–$130K", "Call, paid trial task", None),
    (5, "Fennimore", "Founder outreach", "outreach", MAIL, "sent", "", "", 6),
    (3, "Orchard Nine", "AI Engineer", "application", W, "applied", "$100K–$145K", "Not listed", 7),
    (3, "Bluewillow", "Design Engineer", "application", SITE, "task", "$95K–$135K", "Portfolio walkthrough", None),
    (2, "Skyhook", "Mobile Engineer", "application", W, "applied", "$105K–$150K", "Call, paid work trial", 8),
    (1, "Tidewater Labs", "Founder outreach", "outreach", X, "replied", "", "", None),
    (0, "Emberly", "Founder outreach", "outreach", LI, "sent", "", "", 9),
    (0, "Larkfield", "Founder outreach", "outreach", X, "queued", "", "", None),
    (0, "Bluewillow", "Founding Engineer", "application", W, "queued", "$120K–$170K + equity", "Founder call, paid trial", None),
    (0, "Harborline", "Platform Engineer", "application", SITE, "queued", "$90K–$130K", "Not listed", None),
]

CONTACT = {LI: "Co-founder and CEO", X: "Co-founder and CTO", MAIL: "Founders, via the address on their site"}
NOTES = {"interview": "Work trial booked for next week.", "offer": "Offer received; reply due Friday.", "replied": "Asked for a time to talk.",
         "moving forward": "Passed to the next round; they want a portfolio walkthrough.", "task": "Sent a small paid task.",
         "queued": "Drafted, waiting on this week's application limit.", "rejected": "Wanted someone with more years on a team."}


def main():
    (OUT / "logos").mkdir(parents=True, exist_ok=True)
    for name, (colour, glyph, _) in COMPANIES.items():
        slug = "".join(c if c.isalnum() else "-" for c in name.lower()).strip("-")
        while "--" in slug:
            slug = slug.replace("--", "-")
        (OUT / "logos" / f"{slug}.svg").write_text(
            f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24"><rect width="24" height="24" fill="{colour}"/>'
            f'<path d="{glyph}" fill="none" stroke="#fff" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/></svg>')
    items = []
    for ago, company, role, kind, channel, status, pay, process, follow in ROWS:
        what = COMPANIES[company][2]
        item = dict(date=(TODAY - dt.timedelta(days=ago)).isoformat(), company=company, role=role, kind=kind, channel=channel, status=status,
                    location="Remote", url="https://example.com/jobs", site="https://example.com",
                    message=(f"Hi, I saw you're building {what}. I ship products end to end with coding agents: a calorie tracker on iOS "
                             f"and Android with 20K downloads, and a release pipeline I reuse across six apps. I'd be glad to do a paid "
                             f"work trial so you can judge the work itself."))
        if pay:
            item["pay"] = pay
        if process:
            item["process"] = process
        if kind == "outreach":
            item["contact"] = CONTACT[channel]
        if status in NOTES:
            item["notes"] = NOTES[status]
        if follow is not None:
            item["followup"] = (TODAY + dt.timedelta(days=follow)).isoformat()
        if status != "queued":
            item["chat"] = "https://mail.example.com/thread"
        if status in ("replied", "moving forward", "task", "interview", "offer", "rejected"):
            item["reply"] = "https://mail.example.com/reply"
            middle = ["replied"] if status in ("interview", "offer") else []
            trail = ["sent" if kind == "outreach" else "applied", *middle, status]
            item["history"] = [dict(at=(TODAY - dt.timedelta(days=ago - (n + 1) * ago // len(trail))).isoformat() + " 10:00", status=now, was=was)
                               for n, (was, now) in enumerate(zip(trail, trail[1:]))]
        items.append(item)
    (OUT / "jobs.jsonl").write_text("\n".join(json.dumps(i, ensure_ascii=False) for i in items) + "\n")
    print(f"{len(items)} made-up items in {OUT}")


if __name__ == "__main__":
    main()
