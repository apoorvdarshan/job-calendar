"""Adding, showing and changing applications, in a throwaway folder: python3 -m unittest discover tests"""
import datetime as dt
import json
import os
import sys
import tempfile
import threading
import unittest
import urllib.error
import urllib.request
from http.server import ThreadingHTTPServer
from pathlib import Path
from unittest import mock

os.environ["JOB_CALENDAR_DATA"] = str(Path(tempfile.mkdtemp()) / "data")
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import add  # noqa: E402
import config  # noqa: E402
import server  # noqa: E402

JOB = {"date": dt.date.today().isoformat(), "company": "Pinecrest", "role": "Engineer", "channel": "Work at a Startup", "message": "Hello"}


class Calendar(unittest.TestCase):
    def setUp(self):
        for f in (config.JOBS, config.DATA_DIR / "job-calendar.json"):
            f.unlink(missing_ok=True)
        with mock.patch("builtins.print"):
            add.main([json.dumps(JOB)])

    def test_an_update_keeps_the_rest_and_the_history(self):
        with mock.patch("builtins.print"):
            add.main([json.dumps({**{k: JOB[k] for k in ("date", "company", "role", "channel")}, "status": "interview"})])
        (job,) = server.payload()["items"]
        self.assertEqual((job["status"], job["message"], job["history"][0]["was"]), ("interview", "Hello", "applied"))
        self.assertEqual(job["history"][0]["at"][:10], config.now().date().isoformat())   # the day it changed, not the day it was sent

    def test_every_stage_can_be_set_both_ways(self):
        self.assertEqual(set(server.STATUSES), add.STATUSES)
        for status in server.STATUSES:
            self.assertIsNone(server.update({"id": server.payload()["items"][0]["id"], "status": status}))

    def test_an_update_keeps_a_message_a_message(self):
        with mock.patch("builtins.print"):
            add.main([json.dumps({**JOB, "channel": "X", "kind": "outreach"})])
            add.main([json.dumps({**JOB, "channel": "X", "notes": "Seen"})])
        self.assertEqual([i["kind"] for i in server.payload()["items"] if i["channel"] == "X"], ["outreach"])

    def test_status_is_checked(self):
        with self.assertRaises(SystemExit):
            add.main([json.dumps({**JOB, "status": "maybe"})])
        self.assertEqual(server.update({"id": server.payload()["items"][0]["id"], "status": "maybe"}), "Unknown status")

    def test_links_are_kept_and_checked(self):
        links = {"chat": "https://x.com/i/chat/1-2", "reply": "https://example.com/reply", "links": {"Task": "https://example.com/task"}}
        with mock.patch("builtins.print"):
            add.main([json.dumps({**JOB, **links})])
        (job,) = server.payload()["items"]
        self.assertEqual({k: job[k] for k in links}, links)
        for bad in ({"chat": "javascript:alert(1)"}, {"links": {"Task": "example.com"}}, {"links": ["https://example.com"]}):
            with self.assertRaises(SystemExit):
                add.main([json.dumps({**JOB, **bad})])

    def test_settings(self):
        self.assertEqual([(l["channel"], l["used"], l["cap"]) for l in server.payload()["limits"]], [("Work at a Startup", 1, 5)])
        (config.DATA_DIR / "job-calendar.json").write_text('{"timezone": "Asia/Tokyo", "limits": {}}')
        self.assertEqual(server.payload()["limits"], [])
        self.assertEqual(config.now().utcoffset(), dt.timedelta(hours=9))

    def test_page_answers_only_itself(self):
        http = ThreadingHTTPServer(("127.0.0.1", 0), server.Handler)
        threading.Thread(target=http.serve_forever, daemon=True).start()
        base = f"http://127.0.0.1:{http.server_port}"
        self.assertIn("Job calendar", urllib.request.urlopen(base).read().decode())
        change = json.dumps({"id": server.payload()["items"][0]["id"], "status": "offer"}).encode()
        with self.assertRaises(urllib.error.HTTPError) as refused:
            urllib.request.urlopen(urllib.request.Request(base + "/api/update", change, {"Content-Type": "application/json", "Origin": "https://evil.example"}))
        self.assertEqual(refused.exception.code, 403)
        urllib.request.urlopen(urllib.request.Request(base + "/api/update", change, {"Content-Type": "application/json"}))
        self.assertEqual(server.payload()["items"][0]["status"], "offer")
        with urllib.request.urlopen(base + "/api/items") as fresh:
            tag = fresh.headers["ETag"]
            self.assertEqual(json.load(fresh)["items"][0]["status"], "offer")
        same = urllib.request.Request(base + "/api/items", headers={"If-None-Match": tag})
        with self.assertRaises(urllib.error.HTTPError) as unchanged:
            urllib.request.urlopen(same)
        self.assertEqual(unchanged.exception.code, 304)
        with mock.patch("builtins.print"):
            add.main([json.dumps({**JOB, "company": "</script>"})])
        self.assertEqual(len(json.load(urllib.request.urlopen(same))["items"]), 2)
        config.LOGOS.mkdir(parents=True, exist_ok=True)
        logo = config.LOGOS / "test-logo.png"
        logo.write_bytes(b"not a picture")
        self.addCleanup(logo.unlink)
        with mock.patch.object(add, "small", return_value=None):   # a logo that cannot be shrunk is still shown
            self.assertEqual(urllib.request.urlopen(base + "/logos/test-logo.png").read(), b"not a picture")
        self.assertNotIn('"</script>"', urllib.request.urlopen(base).read().decode())
        http.shutdown()
        http.server_close()


if __name__ == "__main__":
    unittest.main()
