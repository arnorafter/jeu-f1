import json
import tempfile
import unittest
from pathlib import Path

from V117.fixtures_v117 import synthetic_complete_input
from V321.rain_season_launch_v321 import launch_rain_season_v321


class RainSeasonLaunchV321Tests(unittest.TestCase):
    def test_launch_uses_v119_preparation_and_publishes_full_weather_dashboard(self):
        payload = synthetic_complete_input()
        original = json.loads(json.dumps(payload))
        with tempfile.TemporaryDirectory() as folder:
            target = Path(folder) / "season.json"
            result = launch_rain_season_v321(
                payload, target, rain_intensity=0.55, rain_override=True
            )
            saved = json.loads(target.read_text(encoding="utf-8"))

        self.assertEqual(payload, original)
        self.assertEqual(result.published.season.completed_grands_prix, 18)
        self.assertEqual(saved["completed_grands_prix"], 18)
        self.assertEqual(len(saved["rounds"]), 18)
        self.assertEqual(saved["weather_integration"]["version"], "V296")
        self.assertTrue(all(
            report["rain_by_lap"]
            and all(value == 0.55 for value in report["rain_by_lap"].values())
            for report in saved["weather_by_gp"].values()
        ))
        self.assertEqual(result.preparation["fuel_calculated_driver_count"], 0)

    def test_forced_dry_scenario_needs_no_rain_schedule(self):
        with tempfile.TemporaryDirectory() as folder:
            target = Path(folder) / "season.json"
            result = launch_rain_season_v321(
                synthetic_complete_input(), target,
                rain_intensity=0.4, rain_override=False,
            )
            saved = json.loads(target.read_text(encoding="utf-8"))
        self.assertEqual(result.published.season.completed_grands_prix, 18)
        self.assertTrue(all(not report["rain_by_lap"] for report in saved["weather_by_gp"].values()))

    def test_invalid_weather_controls_fail_before_publishing(self):
        for intensity, override in ((None, True), (True, True), (-0.1, True), (1.1, True), (0.5, "rain")):
            with self.subTest(intensity=intensity, override=override), tempfile.TemporaryDirectory() as folder:
                target = Path(folder) / "season.json"
                with self.assertRaises(ValueError):
                    launch_rain_season_v321(
                        synthetic_complete_input(), target,
                        rain_intensity=intensity, rain_override=override,
                    )
                self.assertFalse(target.exists())

    def test_existing_season_is_never_overwritten(self):
        with tempfile.TemporaryDirectory() as folder:
            target = Path(folder) / "season.json"
            target.write_text('{"keep":true}', encoding="utf-8")
            with self.assertRaises(FileExistsError):
                launch_rain_season_v321(
                    synthetic_complete_input(), target,
                    rain_intensity=0.5, rain_override=True,
                )
            self.assertEqual(json.loads(target.read_text(encoding="utf-8")), {"keep": True})


if __name__ == "__main__":
    unittest.main()
