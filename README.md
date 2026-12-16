<p align="center"><img src="icons/logo.png" width="96" alt="Job calendar logo: a sly orange fox"></p>

# Job calendar

Track job applications, outreach and unsent drafts in one local calendar. Find the exact message you sent, see who replied and decide who to follow up with today.

You add records from the command line and update them in the browser. Job calendar uses only the Python 3 standard library. It never submits applications or sends messages.

**[Try the demo](#try-the-demo)** · [Start your own calendar](#start-your-own-calendar) · [Record an application](#record-an-application)

![The month view in the carbon black theme](docs/calendar-dark.png)

| Light theme | Pipeline | Follow-ups due |
|---|---|---|
| ![Light theme](docs/calendar-light.png) | ![Pipeline tab](docs/pipeline-dark.png) | ![Follow-ups due tab](docs/followups-dark.png) |

## Try the demo

The screenshots above use fictional companies and messages from [the demo script](examples/demo.py). Run these commands in a POSIX shell:

```sh
git clone https://github.com/apoorvdarshan/job-calendar.git
cd job-calendar
python3 examples/demo.py
JOB_CALENDAR_DATA=examples/.demo \
JOB_CALENDAR_LOGOS=examples/.demo/logos \
JOB_CALENDAR_PORT=6575 python3 server.py
```

Open http://localhost:6575 and choose **Follow-ups due**. Open the Skyhook founder message and change its status to **replied**. It leaves the due list, and you can find it in **Pipeline** under **In conversation**.

The demo keeps its own records in `examples/.demo/`. Run the demo script again to reset them. Press Ctrl+C to stop the server.

## Start your own calendar

From the repository root, run:

```sh
python3 server.py
```

Open http://localhost:6565. The server listens on `127.0.0.1` and reads your records each time you load the page. Keep it running and use a second terminal in the same directory to add records.

## Record an application

```sh
python3 add.py '{"date":"2027-01-04","company":"Larkfield","role":"Product Engineer",
  "channel":"Work at a Startup","status":"applied","followup":"2027-01-11",
  "location":"Remote","pay":"$80K–$120K","process":"Call, paid trial",
  "message":"I built a tool to reconcile invoices. Could I show you how it handles partial payments?"}'
```

Reload the page and press `/` to search for Larkfield. On the card, you can change **status**, **follow-up date** and **notes**. The page records each status change in the item's history and keeps the original application date.

For scripts and agents, `add.py` matches **company + role + channel** exactly. Repeat those values to update a record. For example, this keeps the message and pay while recording an interview:

```sh
python3 add.py '{"date":"2027-01-04","company":"Larkfield","role":"Product Engineer",
  "channel":"Work at a Startup","status":"interview","notes":"Technical call on Friday."}'
```

Supply `date` and `company` on every call. Changing `date` moves the record on the calendar. For outreach, include `"kind":"outreach"` on updates too, since the command defaults to `application`. To import a batch, use `python3 add.py --file items.jsonl` with one JSON object per line.

| Field | What to enter |
|---|---|
| `date`, `time` | Required date (`YYYY-MM-DD`) and optional time (`HH:MM`) in India Standard Time (UTC+5:30). |
| `company`, `role`, `channel` | Company is required. Include role and channel to distinguish different applications or conversations. |
| `kind`, `contact` | `application` or `outreach`. Use `contact` for the founder or recruiter. |
| `status` | `queued` for unsent drafts, then `applied`, `sent`, `replied`, `interview`, `offer`, `rejected`, `no response` or `withdrawn`. New applications default to `applied` and outreach to `sent`. |
| `followup` | A date (`YYYY-MM-DD`). Only `applied` and `sent` items appear in **Follow-ups due** on or after this date. |
| `message`, `notes` | The exact draft or sent text, plus any private notes. |
| `url`, `location`, `pay`, `process` | Listing link, work location, compensation and interview steps. |

## Views and shortcuts

- **Calendar**: a month grid with one line per application or message, coloured by status. Follow-up dates and the day
  an application limit frees up appear as notes on their day.
- **Day panel**: a card per item with channel, contact, location, pay, interview process, the listing link and the text sent.
- **Pipeline**: four columns: not sent yet, waiting for a reply, in conversation, closed.
- **Not sent yet** and **Follow-ups due** tabs, and filters by channel.
- **Numbers strip**: applications, founder messages, replies with the share answered, interviews, offers, and a local estimate of when the next Work at a Startup slot opens. The estimate assumes 5 applications per 7 days and uses only your logged entries.
- **Search** by company, role, contact or notes (press `/`), and a **Copy message** button on every card.
- Carbon black and light themes, following the system by default.
- **Works at any width**: on smaller laptops and tablets the day panel slides in when you pick a day or an item;
  on phones the month becomes an agenda of the days that have something on them, and the pipeline stacks vertically.

## Storage and settings

Records live in `~/private-outreach/jobs.jsonl` by default, outside the checkout. This plain-text file can contain contacts, pay and full messages. Keep it private and back it up separately.

- `JOB_CALENDAR_DATA` sets the folder containing `jobs.jsonl`. Set it in both terminals so the server and `add.py` use the same file.
- `JOB_CALENDAR_LOGOS` changes where the server looks for logos. `add.py` always saves them in the repository's `logos/` folder.
- `JOB_CALENDAR_PORT` changes the server port (default `6565`). Avoid `6566`: Chrome blocks it.

<details>
<summary>Start automatically on macOS</summary>

Copy [the example launch agent](launchd/com.example.job-calendar.plist) to `~/Library/LaunchAgents/`. Edit the copy to set a unique label and the absolute paths to Python 3 and `server.py`. Stop any manually started server on the same port, then load the agent:

```sh
launchctl bootstrap "gui/$(id -u)" "$HOME/Library/LaunchAgents/com.example.job-calendar.plist"
```

</details>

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

[MIT](LICENSE).
