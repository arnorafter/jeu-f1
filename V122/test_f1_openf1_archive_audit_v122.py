import json
import tempfile
import unittest
import zipfile
from pathlib import Path
from f1_openf1_archive_audit_v122 import summarize_archive

class V122ArchiveAuditTests(unittest.TestCase):
    def test_summarizes_raw_rows_and_marks_absent_tracks(self):
        with tempfile.TemporaryDirectory() as tmp:
            archive_path = Path(tmp) / "fixture.zip"
            manifest = {
                "year": 2024, "source": "OpenF1 public API", "meeting_count": 1,
                "errors": [], "sessions": [{
                    "session": {"session_key": 77, "session_name": "Race", "session_type": "Race", "date_start": "2024-03-24"},
                    "meeting": {"meeting_name": "Australian Grand Prix", "location": "Melbourne", "country_name": "Australia"}
                }]
            }
            with zipfile.ZipFile(archive_path, "w") as z:
                z.writestr("manifest.json", json.dumps(manifest))
                z.writestr("data/77/laps.json", json.dumps([{"lap_duration": 91.2}, {"lap_duration": 91.5}]))
                z.writestr("data/77/drivers.json", json.dumps([{"driver_number": 1}]))
            report = summarize_archive(archive_path)
            self.assertEqual(report["session_count"], 1)
            self.assertEqual(report["endpoint_row_totals"]["laps"], 2)
            self.assertEqual(report["total_rows"], 3)
            coverage = {x["game_circuit"]: x["status"] for x in report["calendar_coverage"]}
            self.assertEqual(coverage["Australia"], "matched")
            self.assertEqual(coverage["Hockenheim"], "not_in_2024_archive")
            self.assertEqual(coverage["Nurburgring"], "not_in_2024_archive")

    def test_matches_accented_sao_paulo_and_canadian_but_not_spain_as_spa(self):
        from f1_openf1_archive_audit_v122 import _norm, GAME_CALENDAR
        self.assertEqual(_norm("São Paulo Grand Prix"), "sao paulo grand prix")
        self.assertIn("canadian", GAME_CALENDAR[2][1])
        self.assertEqual(GAME_CALENDAR[14][0], "Spa")
        self.assertNotIn("spa", GAME_CALENDAR[14][1])

    def test_keeps_session_name_distinct_from_session_type(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / "fixture.zip"
            manifest = {"year": 2024, "sessions": [
                {"session": {"session_key": 1, "session_name": "Sprint", "session_type": "Race"}, "meeting": {"meeting_name": "Chinese Grand Prix"}},
                {"session": {"session_key": 2, "session_name": "Race", "session_type": "Race"}, "meeting": {"meeting_name": "Chinese Grand Prix"}}
            ], "errors": []}
            with zipfile.ZipFile(p, "w") as z:
                z.writestr("manifest.json", json.dumps(manifest))
                for key in ("1", "2"):
                    for ep in ("drivers", "laps", "stints", "pit", "weather", "race_control", "intervals", "position"):
                        z.writestr(f"data/{key}/{ep}.json", "[]")
            report = summarize_archive(p)
            self.assertEqual(report["session_name_counts"], {"Race": 1, "Sprint": 1})
            self.assertEqual(report["session_count"], 2)

if __name__ == "__main__":
    unittest.main()
