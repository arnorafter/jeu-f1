import json
import tempfile
import unittest
import zipfile
from pathlib import Path

from f1_safety_car_reference_v124 import (
    build_safety_car_reference_v124, extract_safety_car_windows_v124,
)

class V124SafetyCarReferenceTests(unittest.TestCase):
    def test_pairs_only_explicit_physical_safety_car_messages(self):
        rows = [
            {"lap_number": 4, "message": "SAFETY CAR DEPLOYED"},
            {"lap_number": 5, "message": "VIRTUAL SAFETY CAR DEPLOYED"},
            {"lap_number": 7, "message": "SAFETY CAR IN THIS LAP"},
            {"lap_number": 8, "message": "GREEN FLAG"},
        ]
        windows = extract_safety_car_windows_v124(rows, 123, 20)
        self.assertEqual(len(windows), 1)
        self.assertEqual((windows[0].start_lap, windows[0].end_lap), (4, 7))
        self.assertEqual(windows[0].incident_id, "openf1-123-sc-1")
        interval = windows[0].to_v99_interval()
        self.assertEqual((interval.start_lap, interval.end_lap), (4, 7))

    def test_unpaired_or_invalid_lap_messages_do_not_create_windows(self):
        rows = [
            {"lap_number": 2, "message": "SAFETY CAR IN THIS LAP"},
            {"lap_number": None, "message": "SAFETY CAR DEPLOYED"},
            {"lap_number": 99, "message": "SAFETY CAR DEPLOYED"},
        ]
        self.assertEqual(extract_safety_car_windows_v124(rows, "x", 10), ())

    def test_second_deployment_replaces_ambiguous_open_window(self):
        rows = [
            {"lap_number": 2, "message": "SAFETY CAR DEPLOYED"},
            {"lap_number": 4, "message": "SAFETY CAR DEPLOYED"},
            {"lap_number": 7, "message": "SAFETY CAR IN THIS LAP"},
        ]
        windows = extract_safety_car_windows_v124(rows, "s", 12)
        self.assertEqual(len(windows), 1)
        self.assertEqual((windows[0].start_lap, windows[0].end_lap), (4, 7))

    def test_builds_calendar_reference_from_race_sessions_only(self):
        with tempfile.TemporaryDirectory() as tmp:
            archive = Path(tmp) / "raw.zip"
            manifest = {
                "year": 2024,
                "sessions": [
                    {"session": {"session_key": 10, "session_name": "Race", "total_laps": 10},
                     "meeting": {"meeting_name": "Australian Grand Prix"}},
                    {"session": {"session_key": 11, "session_name": "Sprint", "total_laps": 10},
                     "meeting": {"meeting_name": "Australian Grand Prix"}},
                ],
            }
            with zipfile.ZipFile(archive, "w") as z:
                z.writestr("manifest.json", json.dumps(manifest))
                z.writestr("data/10/laps.json", json.dumps([
                    {"lap_number": lap} for lap in range(1, 11)
                ]))
                z.writestr("data/10/race_control.json", json.dumps([
                    {"lap_number": 3, "message": "SAFETY CAR DEPLOYED"},
                    {"lap_number": 6, "message": "SAFETY CAR IN THIS LAP"},
                    {"lap_number": 7, "message": "VIRTUAL SAFETY CAR DEPLOYED"},
                ]))
            report = build_safety_car_reference_v124(archive)
            australia = next(x for x in report["grand_prix"] if x["gp"] == "Australia")
            self.assertEqual(len(australia["sessions"]), 1)
            self.assertEqual(australia["sessions"][0]["safety_car_windows"][0]["start_lap"], 3)
            self.assertEqual(australia["sessions"][0]["safety_car_windows"][0]["end_lap"], 6)

if __name__ == "__main__":
    unittest.main(verbosity=2)
