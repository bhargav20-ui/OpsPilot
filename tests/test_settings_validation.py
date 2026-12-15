import json
import tempfile
import unittest
from pathlib import Path
from opspilot.config import load_config


class Settings(unittest.TestCase):
    def test_config(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "config.json"
            for url in ("https://", "https://user:pass@example.org", "https://host:0", "https://bad host"):
                path.write_text(json.dumps({"websites":[url]}))
                with self.assertRaises(ValueError):
                    load_config(path)
            path.write_text(json.dumps({"websites": ["https://example.org"]*2}))
            self.assertEqual(len(load_config(path).websites), 1)
            path.write_text(json.dumps({"websites":["https://example.org"],"request_timeout_seconds":float("nan")}))
            with self.assertRaises(ValueError):
                load_config(path)
