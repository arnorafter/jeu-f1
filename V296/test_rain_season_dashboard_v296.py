import json
import tempfile
import unittest
from pathlib import Path

from V114.f1_new_game_setup_v114 import OFFICIAL_GPS
from V117.fixtures_v117 import synthetic_complete_input
from V293.season_weather_binding_v293 import build_season_plans_v293
from V296.rain_season_dashboard_v296 import publish_rain_enabled_season_v296


class RainSeasonDashboardV296Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        payload = synthetic_complete_input()
        cls.plans = tuple(build_season_plans_v293(payload)["plans"])

    def test_publishes_all_18_rainy_rounds_in_the_existing_dashboard_contract(self):
        intensities = {gp: 0.6 for gp in OFFICIAL_GPS}
        with tempfile.TemporaryDirectory() as folder:
            target = Path(folder) / "season.json"
            published = publish_rain_enabled_season_v296(
                self.plans, target, rain_intensity_by_gp=intensities,
                rain_override=True,
            )
            saved = json.loads(target.read_text(encoding="utf-8"))

            self.assertEqual(published.dashboard_path, target)
            self.assertEqual(saved["schema_version"], 1)
            self.assertEqual(saved["completed_grands_prix"], 18)
            self.assertEqual(saved["grand_prix_order"], list(OFFICIAL_GPS))
            self.assertEqual(len(saved["rounds"]), 18)
            self.assertTrue(all(len(row["classification"]) == 18 for row in saved["rounds"]))
            self.assertEqual(len(saved["driver_championship"]), 18)
            self.assertEqual(len(saved["team_championship"]), 6)
            self.assertEqual(list(saved["weather_by_gp"]), list(OFFICIAL_GPS))
            self.assertEqual(saved["weather_integration"]["version"], "V296")
            self.assertTrue(saved["weather_integration"]["deterministic"])
            self.assertTrue(all(saved["weather_by_gp"][gp]["rain_by_lap"] for gp in OFFICIAL_GPS))
            self.assertEqual(
                saved["driver_championship"],
                [
                    {"rank": row.rank, "driver": row.driver, "team": row.team,
                     "points": row.points, "race_starts": row.race_starts}
                    for row in published.season.championship.drivers
                ],
            )
            with self.assertRaisesRegex(FileExistsError, "already exists"):
                publish_rain_enabled_season_v296(
                    self.plans, target, rain_intensity_by_gp=intensities,
                    rain_override=True,
                )
            self.assertEqual(json.loads(target.read_text(encoding="utf-8")), saved)


if __name__ == "__main__":
    unittest.main()
