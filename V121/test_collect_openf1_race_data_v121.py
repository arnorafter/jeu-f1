import tempfile
import unittest
import zipfile
import json
from pathlib import Path

from collect_openf1_race_data_v121 import collect_race_data


class V121CollectorTests(unittest.TestCase):
    def test_collects_race_sessions_and_all_raw_endpoints(self):
        calls = []

        def fake_fetch(url):
            calls.append(url)
            if "/meetings?" in url:
                return [{"meeting_key": 100, "meeting_name": "Test GP", "year": 2024}]
            if "/sessions?" in url:
                return [
                    {"session_key": 900, "meeting_key": 100, "session_type": "Race", "session_name": "Race", "date_start": "2024-01-01"},
                    {"session_key": 901, "meeting_key": 100, "session_type": "Race", "session_name": "Sprint", "date_start": "2024-01-02"},
                ]
            endpoint = url.split("/v1/")[1].split("?")[0]
            return [{"endpoint": endpoint, "session_key": 900}]

        with tempfile.TemporaryDirectory() as folder:
            output = Path(folder) / "race.zip"
            manifest = collect_race_data(2024, output, fetch_json=fake_fetch)
            self.assertTrue(output.exists())
            self.assertEqual(manifest["race_session_count"], 2)
            self.assertEqual(manifest["session_name_filter"], "none; raw session_type=Race records are retained")
            self.assertEqual(len(manifest["row_counts"]), 16)
            self.assertFalse(manifest["errors"])
            with zipfile.ZipFile(output) as archive:
                saved = json.loads(archive.read("manifest.json"))
                self.assertEqual(saved["race_session_count"], 2)
                self.assertEqual(saved["limitations"][-2], "OpenF1 session_type=Race includes main Race and Sprint-named sessions; raw sessions are both retained.")
                self.assertEqual(json.loads(archive.read("data/900/laps.json"))[0]["endpoint"], "laps")
                self.assertIn("data/901/laps.json", archive.namelist())

    def test_fails_closed_when_no_race_sessions_are_returned(self):
        def fake_fetch(url):
            if "/meetings?" in url:
                return []
            return []

        with tempfile.TemporaryDirectory() as folder:
            with self.assertRaisesRegex(RuntimeError, "No Race sessions"):
                collect_race_data(2024, Path(folder) / "race.zip", fetch_json=fake_fetch)

    def test_preserves_missing_data_as_empty_not_invented_rows(self):
        def fake_fetch(url):
            if "/meetings?" in url:
                return [{"meeting_key": 100}]
            if "/sessions?" in url:
                return [{"session_key": 900, "meeting_key": 100, "session_type": "Race"}]
            return []

        with tempfile.TemporaryDirectory() as folder:
            output = Path(folder) / "race.zip"
            manifest = collect_race_data(2024, output, fetch_json=fake_fetch)
            self.assertEqual(manifest["row_counts"]["900/laps.json"], 0)
            self.assertEqual(manifest["row_counts"]["900/stints.json"], 0)
            self.assertFalse(manifest["errors"])


if __name__ == "__main__":
    unittest.main()
