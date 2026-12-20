<p align="center"><img src="icons/logo.png" width="96" alt="Job calendar logo: a sly orange fox"></p>

# Job calendar

A small local page that shows every job application, founder message and unsent draft: which company and role, which
channel, when, the exact text that was sent, and what happened afterwards.

It runs at http://localhost:6565, needs only Python 3 (no packages), and never applies or sends anything itself.

![The month view in the carbon black theme](docs/calendar-dark.png)

| Light theme | Pipeline | Follow-ups due |
|---|---|---|
| ![Light theme](docs/calendar-light.png) | ![Pipeline tab](docs/pipeline-dark.png) | ![Follow-ups due tab](docs/followups-dark.png) |

The screenshots use made-up companies and messages from `examples/demo.py`.

## What it shows

- **Calendar**: a month grid with one line per application or message, coloured by status. Follow-up dates and the day
  an application limit frees up appear as notes on their day.
- **Day panel**: a card per item with channel, contact, location, pay, interview process, the listing link and the text sent.
- **Pipeline**: four columns: not sent yet, waiting for a reply, in conversation, closed.
- **Channel filters** show counts for the displayed month, including follow-ups from earlier months. Each job counts
  once. **Pipeline** covers all months; **Not sent yet** and **Follow-ups due** show only channels with matching items.
- **Numbers strip**: applications, founder messages, replies with the share answered, interviews, offers, and the
  Work at a Startup allowance (5 applications per 7 days) with the day it frees up.
- **Search** by company, role, contact or notes (press `/`), and a **Copy message** button on every card.
- On a card you can change the **status**, set a **follow-up date** and edit **notes**. Those three are the only things
  the page writes; each status change is kept in the item's history.
- Carbon black and light themes, following the system by default.
- **Works at any width**: on smaller laptops and tablets the day panel slides in when you pick a day or an item;
  on phones the month becomes an agenda of the days that have something on them, and the pipeline stacks vertically.

## Run it

```
python3 server.py            # then open http://localhost:6565
```

To keep it running on macOS, copy `launchd/com.example.job-calendar.plist` to `~/Library/LaunchAgents/`, fix the path
and label, and `launchctl bootstrap gui/$(id -u) <that file>`.

## Data

Everything lives outside this repository, in `~/private-outreach/jobs.jsonl` (or the folder in `$JOB_CALENDAR_DATA`),
one JSON object per line.

Add or update an item (agents call this whenever they apply, message someone, draft something, or learn an outcome):

```
python3 add.py '{"date":"2027-01-04","company":"Acme","role":"Product Engineer","channel":"Work at a Startup",
  "status":"applied","url":"https://...","location":"Remote","pay":"$80K-$120K","process":"Call, paid trial",
  "message":"the exact text sent"}'
```

`date` (YYYY-MM-DD, IST) and `company` are required. An item is matched by company + role + channel, so sending it
again updates it, and fields you leave out keep their old value.

- `kind`: `application` (default) or `outreach` (a message to a founder or recruiter; add `contact`).
- `status`: `queued` (drafted, not sent), `applied`, `sent`, `replied`, `interview`, `offer`, `rejected`,
  `no response`, `withdrawn`.
- `followup`: a date to check back; it shows on the calendar and, once reached with no reply, under Follow-ups due.
- `notes`, `time` (HH:MM, IST).

## Try it with demo data

```
python3 examples/demo.py
JOB_CALENDAR_DATA=examples/.demo JOB_CALENDAR_LOGOS=examples/.demo/logos JOB_CALENDAR_PORT=6575 python3 server.py   # http://localhost:6575
```

`JOB_CALENDAR_DATA`, `JOB_CALENDAR_LOGOS` and `JOB_CALENDAR_PORT` set the data folder, the folder of company logos and
the port. (Avoid port 6566: Chrome refuses to open it.)

## Logos and icons

- **Company logos**: add `"logo"` (an image URL or a local file) or `"site"` (the company's website, whose icon is
  used) to an item. `add.py` copies the image once into `logos/`, named after the company, and every item of that
  company shows it. `python3 add.py --logos` fetches any that are missing. A company with no logo gets a coloured tile
  with its initial. `logos/` is not committed.
- **Channel marks**: `icons/p-<name>.svg`, mapped to channels in `page.html` (`CHANNEL`). LinkedIn, X, GitHub and Instagram
  are from Simple Icons (CC0); the others are drawn for this project. An unknown channel shows its first letter.
- `icons/logo.png` is the page's logo (a fox, drawn to pair with the marketing calendar's rooster) and
  `icons/favicon.png` its 64 px favicon.

## License

MIT. See `LICENSE`.
