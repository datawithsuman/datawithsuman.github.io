import contextlib
import io
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from urllib.error import HTTPError

import fetch_jobs as jobs


class RefreshTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        root = Path(tmp.name)
        self.feed = root / "jobs.json"
        self.output = root / "published.json"
        self.seen = root / "seen.json"
        self.seen.write_text("{}")
        (root / "companies.csv").write_text("company,how_we_get_jobs,source,board_id\n" +
            "".join(f"C{i},Automatic,workday,test\n" for i in range(106)))
        self.feed.write_text(json.dumps({"jobs": [
            dict(company="C0", title="ML Engineer", location="India", url=f"https://example.org/{age}",
                 posted=(jobs.NOW.date() - jobs.dt.timedelta(days=age)).isoformat())
            for age in (1, 9)]}))
        self.original = self.feed.read_text()
        self.output.write_text(self.original)

    def refresh(self, failures, fresh=True):
        def fetch(row):
            if int(row["company"][1:]) < failures:
                return row, [], "HTTP 429"
            if fresh and row["company"] == "C105":
                return row, [jobs.job("C105", "Data Scientist", "India", jobs.NOW, "https://example.org/new")], None
            return row, [], None

        with patch.object(jobs, "HERE", self.feed.parent), patch.object(jobs, "fetch", fetch), \
                patch.object(jobs, "add_experience", return_value=""), \
                patch("sys.argv", ["test", str(self.output)]), contextlib.redirect_stdout(io.StringIO()):
            jobs.main()

    def test_partial_refresh(self):
        self.refresh(36)
        data = json.loads(self.feed.read_text())
        self.assertEqual(data, json.loads(self.output.read_text()))
        self.assertEqual((data["failed_sources"], data["sources"]), (36, 106))
        self.assertEqual([j["company"] for j in data["jobs"]], ["C105", "C0"])
        self.assertIsNotNone(jobs.dt.datetime.fromisoformat(data["updated_at"]).tzinfo)

    def test_success_removes_closed_jobs(self):
        self.refresh(0)
        self.assertEqual(json.loads(self.feed.read_text())["count"], 1)

    def test_major_outage_preserves_files(self):
        with self.assertRaises(SystemExit):
            self.refresh(53)
        self.assertEqual(self.feed.read_text(), self.original)
        self.assertEqual(self.output.read_text(), self.original)
        self.assertEqual(self.seen.read_text(), "{}")

    def test_empty_partial_refresh_is_blocked(self):
        self.feed.write_text('{"jobs":[]}')
        with self.assertRaises(SystemExit):
            self.refresh(2, fresh=False)
        self.assertEqual(self.output.read_text(), self.original)


class RequestTests(unittest.TestCase):
    @patch("time.sleep")
    @patch("urllib.request.urlopen")
    def test_retry_after(self, opener, sleep):
        url = "https://example.org/"
        opener.side_effect = [HTTPError(url, 429, "", {"Retry-After": "24"}, None), io.BytesIO(b"{}")]
        self.assertEqual(jobs.get(url), {})
        sleep.assert_called_once_with(24)

    @patch("time.sleep")
    @patch("urllib.request.urlopen")
    def test_long_delay(self, opener, sleep):
        url = "https://example.org/"
        opener.side_effect = HTTPError(url, 429, "", {"Retry-After": "3600"}, None)
        with self.assertRaises(HTTPError):
            jobs.get(url)
        sleep.assert_not_called()
        self.assertEqual(opener.call_count, 1)

    @patch("urllib.request.urlopen", return_value=io.BytesIO(b"<html>Maintenance</html>"))
    def test_maintenance(self, opener):
        with self.assertRaisesRegex(ValueError, "HTML"):
            jobs.get("https://example.org/")
        self.assertEqual(opener.call_count, 1)

    @patch.object(jobs, "_workday_next", 0)
    @patch.object(jobs, "_workday_throttles", 0)
    @patch("time.monotonic", return_value=100)
    @patch("time.sleep")
    @patch("urllib.request.urlopen")
    def test_separate_tenants_share_a_cooldown(self, opener, sleep, clock):
        url = "https://one.wd1.myworkdayjobs.com/"
        opener.side_effect = [HTTPError(url, 429, "", {"Retry-After": "24"}, None), io.BytesIO(b"{}")]
        with self.assertRaises(HTTPError):
            jobs.get(url, tries=1)
        jobs.get("https://two.wd5.myworkdayjobs.com/")
        sleep.assert_called_with(24)

    @patch.object(jobs, "_workday_throttles", 6)
    @patch("urllib.request.urlopen")
    def test_repeated_throttling_pauses_workday_only(self, opener):
        with self.assertRaisesRegex(RuntimeError, "paused"):
            jobs.get("https://one.wd1.myworkdayjobs.com/")
        opener.assert_not_called()
        opener.return_value = io.BytesIO(b"{}")
        self.assertEqual(jobs.get("https://example.org/"), {})
