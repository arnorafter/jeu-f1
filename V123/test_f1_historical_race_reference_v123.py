import json
import tempfile
import unittest
import zipfile
from pathlib import Path
from f1_historical_race_reference_v123 import build_race_reference_v123, get_gp_reference_v123

class V123HistoricalReferenceTests(unittest.TestCase):
    def make_archive(self, path):
        manifest = {
            "schema": "jeu-f1-openf1-race-archive-v121",
            "year": 2024, "errors": [],
            "sessions": [
                {"session": {"session_key": 10, "session_name": "Race", "session_type": "Race", "date_start": "2024-03-24"},
                 "meeting": {"meeting_name": "Australian Grand Prix"}},
                {"session": {"session_key": 11, "session_name": "Sprint", "session_type": "Race"},
                 "meeting": {"meeting_name": "Australian Grand Prix"}},
            ]
        }
        with zipfile.ZipFile(path, "w") as z:
            z.writestr("manifest.json", json.dumps(manifest))
            z.writestr("data/10/laps.json", json.dumps([
                {"lap_duration": 90.0, "lap_number": 1, "is_pit_out_lap": False, "driver_number": 1},
                {"lap_duration": 91.0, "lap_number": 2, "is_pit_out_lap": False, "driver_number": 1},
                {"lap_duration": 120.0, "lap_number": 3, "is_pit_out_lap": True, "driver_number": 1},
            ]))
            z.writestr("data/10/drivers.json", json.dumps([{"driver_number": 1}, {"driver_number": 2}]))
            z.writestr("data/10/stints.json", json.dumps([
                {"compound": "MEDIUM", "lap_start": 1, "lap_end": 2}
            ]))
            z.writestr("data/10/pit.json", json.dumps([{"pit_duration": 22.0}]))
            z.writestr("data/10/weather.json", json.dumps([{"air_temperature": 25.0, "track_temperature": 30.0}]))
            z.writestr("data/10/race_control.json", json.dumps([
                {"message": "SAFETY CAR DEPLOYED"}, {"message": "VIRTUAL SAFETY CAR DEPLOYED"}
            ]))
            for endpoint in ("intervals", "position"):
                z.writestr(f"data/10/{endpoint}.json", "[]")
            for endpoint in ("drivers", "laps", "stints", "pit", "weather", "race_control", "intervals", "position"):
                z.writestr(f"data/11/{endpoint}.json", "[]")

    def test_builds_real_race_only_profile_and_excludes_sprint(self):
        with tempfile.TemporaryDirectory() as tmp:
            archive = Path(tmp) / "raw.zip"
            self.make_archive(archive)
            report = build_race_reference_v123(archive)
            self.assertEqual(report["race_session_count"], 1)
            self.assertEqual(report["matched_gp_count"], 1)
            australia = next(x for x in report["grand_prix"] if x["gp"] == "Australia")
            self.assertEqual(australia["source_session_keys"], ["10"])
            self.assertEqual(australia["valid_lap_observations"], 2)
            self.assertEqual(australia["median_lap_s"], 90.5)
            self.assertEqual(australia["driver_counts"], [2])
            self.assertEqual(australia["stint_count"], 1)
            self.assertEqual(australia["pit_stop_observations"], 1)
            self.assertEqual(australia["sessions"][0]["safety_car_message_count"], 1)
            self.assertEqual(australia["sessions"][0]["virtual_safety_car_message_count"], 1)

    def test_missing_circuits_remain_explicit_and_unmodified(self):
        with tempfile.TemporaryDirectory() as tmp:
            archive = Path(tmp) / "raw.zip"
            self.make_archive(archive)
            report = build_race_reference_v123(archive)
            for gp in ("Hockenheim", "Nürburgring"):
                reference = get_gp_reference_v123(gp, path=Path(tmp) / "not-created.json")
                self.assertIsNone(reference)
            missing = {x["gp"] for x in report["grand_prix"] if x["status"] == "no_2024_historical_reference"}
            self.assertIn("Hockenheim", missing)
            self.assertIn("Nürburgring", missing)
            self.assertEqual(report["usage_policy"]["mode"], "historical_reference_only")

if __name__ == "__main__":
    unittest.main()
