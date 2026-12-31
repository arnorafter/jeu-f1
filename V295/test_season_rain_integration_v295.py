import unittest

from V114.f1_new_game_setup_v114 import OFFICIAL_GPS
from V117.fixtures_v117 import synthetic_complete_input
from V293.season_weather_binding_v293 import build_season_plans_v293
from V295.season_rain_integration_v295 import (
    SeasonRainIntegrationErrorV295,
    simulate_rain_enabled_season_v295,
)


class SeasonRainIntegrationV295Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        payload = synthetic_complete_input()
        cls.plans = build_season_plans_v293(payload)["plans"]

    def test_runs_all_18_gps_with_rain_physics_and_championship(self):
        intensities = {gp: 0.6 for gp in OFFICIAL_GPS}
        result = simulate_rain_enabled_season_v295(
            self.plans, rain_intensity_by_gp=intensities, rain_override=True
        )
        self.assertEqual(result.completed_grands_prix, 18)
        self.assertEqual(result.grand_prix_order, OFFICIAL_GPS)
        self.assertEqual(len(result.classified_races), 18)
        self.assertEqual(result.championship.completed_grands_prix, 18)
        self.assertEqual(result.championship.grand_prix, OFFICIAL_GPS)
        self.assertEqual(len(result.championship.drivers), 18)
        self.assertEqual(len(result.championship.teams), 6)
        for gp in OFFICIAL_GPS:
            report = result.weather_by_gp[gp]
            self.assertFalse(report["historical_observation"])
            self.assertTrue(report["deterministic"])
            self.assertTrue(report["rain_by_lap"])
            race = result.classified_races[OFFICIAL_GPS.index(gp)]
            wet_laps = set(report["rain_by_lap"])
            ledger = race.race.result.physics_ledger
            wet_rows = [row for row in ledger if row.lap in wet_laps]
            self.assertEqual(len(wet_rows), 18 * len(wet_laps))
            self.assertTrue(all(any("Slick-only model" in warning for warning in row.warnings)
                                for row in wet_rows))

    def test_preserves_v103_future_round_adjuster_contract(self):
        observed_completed_counts = []
        def adjuster(plan, completed):
            observed_completed_counts.append(len(completed))
            return plan
        result = simulate_rain_enabled_season_v295(
            self.plans,
            rain_intensity_by_gp={gp: 0.5 for gp in OFFICIAL_GPS},
            rain_override=True,
            plan_adjuster=adjuster,
        )
        self.assertEqual(result.completed_grands_prix, 18)
        self.assertEqual(observed_completed_counts, list(range(18)))

    def test_weather_and_season_results_are_reproducible(self):
        intensities = {gp: 0.45 for gp in OFFICIAL_GPS}
        first = simulate_rain_enabled_season_v295(
            self.plans, rain_intensity_by_gp=intensities, rain_override=True
        )
        second = simulate_rain_enabled_season_v295(
            self.plans, rain_intensity_by_gp=intensities, rain_override=True
        )
        self.assertEqual(first.weather_by_gp, second.weather_by_gp)
        self.assertEqual(first.classified_races, second.classified_races)
        self.assertEqual(first.championship, second.championship)

    def test_missing_rain_intensity_is_rejected(self):
        with self.assertRaisesRegex(SeasonRainIntegrationErrorV295, "explicit rain intensity"):
            simulate_rain_enabled_season_v295(
                self.plans, rain_intensity_by_gp={}, rain_override=True
            )

    def test_extra_intensity_for_dry_season_is_rejected(self):
        with self.assertRaisesRegex(SeasonRainIntegrationErrorV295, "without generated rain"):
            simulate_rain_enabled_season_v295(
                self.plans, rain_intensity_by_gp={"Abu Dhabi": 0.5}, rain_override=False
            )

    def test_official_calendar_and_roster_are_mandatory(self):
        with self.assertRaisesRegex(SeasonRainIntegrationErrorV295, "official order"):
            simulate_rain_enabled_season_v295(
                self.plans[:-1], rain_intensity_by_gp={}, rain_override=False
            )


if __name__ == "__main__":
    unittest.main()
