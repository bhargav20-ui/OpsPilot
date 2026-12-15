import csv
import json
import tempfile
import unittest
from pathlib import Path

from opspilot.reporter import save_report


class ReporterTests(unittest.TestCase):
    def test_writes_text_json_and_csv_history(self):
        report = {
            "system": {
                "timestamp": "2026-01-01T12:00:00+05:30",
                "hostname": "test-machine",
                "cpu_percent": 12.0,
                "ram_percent": 34.0,
            },
            "summary": {
                "websites_checked": 3,
                "websites_online": 1,
                "websites_with_issues": 2,
                "alert_count": 1,
            },
            "websites": [
                {
                    "url": "https://example.com",
                    "status": "online",
                    "http_status": 200,
                    "response_time_ms": 12.34,
                    "error": None,
                },
                {
                    "url": "https://example.com/error",
                    "status": "http_error",
                    "http_status": 503,
                    "response_time_ms": 20.5,
                    "error": "Service Unavailable",
                },
                {
                    "url": "https://example.com/timeout",
                    "status": "unreachable",
                    "http_status": None,
                    "response_time_ms": 1000,
                    "error": "timed out",
                },
            ],
            "alerts": [{"severity": "critical", "message": "Endpoint timed out."}],
        }
        with tempfile.TemporaryDirectory() as tmp:
            path = save_report(report, tmp)
            self.assertTrue(path.exists())
            self.assertRegex(path.name, r"^report_\d{8}_\d{6}_\d{6}\.json$")
            self.assertEqual(json.loads(path.read_text(encoding="utf-8"))["summary"]["alert_count"], 1)
            text = path.with_suffix(".txt").read_text(encoding="utf-8")
            self.assertIn("Checked at: 2026-01-01T12:00:00+05:30", text)
            self.assertIn("CPU usage: 12.0%", text)
            self.assertIn("RAM usage: 34.0%", text)
            self.assertIn("Websites online: 1/3", text)
            self.assertIn("https://example.com | ONLINE | HTTP 200 | 12.34 ms", text)
            self.assertIn("HTTP ERROR | HTTP 503 | 20.50 ms | Service Unavailable", text)
            self.assertIn("UNREACHABLE | 1000.00 ms | timed out", text)
            self.assertIn("[CRITICAL] Endpoint timed out.", text)
            with (Path(tmp) / "history.csv").open(encoding="utf-8", newline="") as file:
                rows = list(csv.DictReader(file))
            self.assertEqual(len(rows), 1)
            self.assertEqual(rows[0]["websites_online"], "1")


if __name__ == "__main__":
    unittest.main()
