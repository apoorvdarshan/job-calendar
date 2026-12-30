<p align="center"><img src="https://raw.githubusercontent.com/apoorvdarshan/job-calendar/main/icons/logo.png" width="96" alt="Job calendar logo: a sly orange fox"></p>

# Job calendar

A small local page that shows every job application, founder message and unsent draft: which company and role, which
channel, when, the exact text that was sent, and what happened afterwards.

It runs at http://localhost:6565, needs only Python 3.9 or newer (no packages), and never applies or sends anything itself.

```
uvx job-calendar            # run it without installing anything
pip install job-calendar    # or install the command, then run: job-calendar
```

![The month view in the carbon black theme](https://raw.githubusercontent.com/apoorvdarshan/job-calendar/main/docs/calendar-dark.png)

| Light theme | Pipeline | Follow-ups due |
|---|---|---|
| ![Light theme](https://raw.githubusercontent.com/apoorvdarshan/job-calendar/main/docs/calendar-light.png) | ![Pipeline tab](https://raw.githubusercontent.com/apoorvdarshan/job-calendar/main/docs/pipeline-dark.png) | ![Follow-ups due tab](https://raw.githubusercontent.com/apoorvdarshan/job-calendar/main/docs/followups-dark.png) |

The screenshots use made-up companies and messages from `examples/demo.py`.

## What it shows

- **Calendar**: a month grid with one line per application or message, coloured by status. Follow-up dates and the day
  an application limit frees up appear as notes on their day.
- **Day panel**: a card per item with channel, contact, location, pay, interview process and the text sent, with buttons for
  their reply, the chat or email thread, the listing or profile, and the other items at the same company.
- **Pipeline**: five columns: not sent yet, waiting for a reply, in conversation, moving forward, closed.
- **Channel filters** show counts for the displayed month, including follow-ups from earlier months. Each job counts
  once. **Pipeline** covers all months; **Not sent yet** and **Follow-ups due** show only channels with matching items.
- **Numbers strip**: applications, founder messages, replies with the share answered, moving forward, interviews, offers, rejections, and the
  Work at a Startup allowance (5 applications per 7 days) with the day it frees up. Click a number to list what it counts.
- **Search** by company, role, contact or notes (press `/`), and a **Copy message** button on every card.
- On a card you can change the **status**, set a **follow-up date** and edit **notes**. Those three are the only things
  the page writes; each status change is kept in the item's history.
- Carbon black and light themes, following the system by default.
- **Works at any width**: on smaller laptops and tablets the day panel slides in when you pick a day or an item;
  on phones the month becomes an agenda of the days that have something on them, and the pipeline stacks vertically.

## Run it

```
job-calendar                 # then open http://localhost:6565
```

From a checkout of this repository, `python3 server.py` does the same, and `python3 add.py` is `job-calendar add`.

To keep a checkout running on macOS, copy `launchd/com.example.job-calendar.plist` to `~/Library/LaunchAgents/`, fix the path
and label, and `launchctl bootstrap gui/$(id -u) <that file>`.

## Data

Everything stays on your computer, in `~/.job-calendar/jobs.jsonl` (or the folder in `$JOB_CALENDAR_DATA`), one JSON
object per line.

An optional `job-calendar.json` beside it sets a time zone, when the calendar should not follow your computer's, and how
many applications a site allows per 7 days: `{"timezone": "Europe/Berlin", "limits": {"Work at a Startup": 5}}`.

Add or update an item (agents call this whenever they apply, message someone, draft something, or learn an outcome):

```
job-calendar add '{"date":"2027-01-04","company":"Acme","role":"Product Engineer","channel":"Work at a Startup",
  "status":"applied","url":"https://...","location":"Remote","pay":"$80K-$120K","process":"Call, paid trial",
  "message":"the exact text sent"}'
```

`date` (YYYY-MM-DD) and `company` are required. An item is matched by company + role + channel, so sending it
again updates it, and fields you leave out keep their old value.

- `kind`: `application` (default) or `outreach` (a message to a founder or recruiter; add `contact`).
- `status`: `queued` (drafted, not sent), `applied`, `sent`, `replied`, `moving forward` (they want a next step),
  `task` (a test or paid trial), `interview`, `offer`, `rejected`, `no response`, `withdrawn`. Each change is dated, and
  the item shows the steps it went through.
- `followup`: a date to check back; it shows on the calendar and, once reached with no reply, under Follow-ups due.
- `url`: the listing, or the person's profile. `chat`: the conversation or email thread. `reply`: their answer.
  `links`: anything else, as `{"label": "https://..."}`. Each one becomes a button on the item.
- `notes`, `time` (HH:MM, your time).

## Try it with demo data

```
python3 examples/demo.py
JOB_CALENDAR_DATA=examples/.demo JOB_CALENDAR_LOGOS=examples/.demo/logos JOB_CALENDAR_PORT=6575 python3 server.py   # http://localhost:6575
```

`JOB_CALENDAR_DATA`, `JOB_CALENDAR_LOGOS` and `JOB_CALENDAR_PORT` set the data folder, the folder of company logos and
the port. (Avoid port 6566: Chrome refuses to open it.)

## Logos and icons

- **Company logos**: add `"logo"` (an image URL or a local file) or `"site"` (the company's website, whose icon is
  used) to an item. It is copied once into `logos/` in your data folder, named after the company, and every item of that
  company shows it. The page shows a small copy, made with ffmpeg or `sips` when one is there. `job-calendar add --logos` fetches any that are missing. A company with no logo gets a coloured tile
  with its initial. A checkout that already has a `logos/` folder keeps using that one.
- **Channel marks**: `icons/p-<name>.svg`, mapped to channels in `page.html` (`CHANNEL`). LinkedIn, X, GitHub, Instagram and Ko-fi
  are from Simple Icons (CC0); the others are drawn for this project. An unknown channel shows its first letter.
- `icons/logo.png` is the page's logo (a fox, drawn to pair with the marketing calendar's rooster) and
  `icons/favicon.png` its 64 px favicon.

## License

MIT. See `LICENSE`.
