import unittest
from dataclasses import replace

from V101.f1_event_driven_race_engine_v101 import RaceConfigV91, simulate_event_driven_race_v101
from V117.f1_season_plan_builder_v117 import build_season_plans_v117
from V117.fixtures_v117 import synthetic_complete_input
from V315.live_rain_config_v315 import (
    LiveRainConfigErrorV315, LiveRainRaceConfigV315, prepare_live_rain_config_v315,
)
from V292.procedural_race_weather_v292 import generate_race_weather_v292


class LiveRainConfigV315Tests(unittest.TestCase):
    def setUp(self):
        self.payload = synthetic_complete_input()
        self.plan = build_season_plans_v117(self.payload)[0]

    def _rainy_report(self):
        for seed in range(1, 10000):
            report = generate_race_weather_v292("Abu Dhabi", self.plan.config.race_laps, seed, rain_override=True)
            if any(row["rainfall"] == "RAIN" for row in report["timeline"]):
                return report
        self.fail("Could not generate a deterministic rainy timeline")

    def test_rain_is_observational_without_explicit_intensity(self):
        report = self._rainy_report()
        config, status = prepare_live_rain_config_v315(self.plan.config, report)
        self.assertIs(config, self.plan.config)
        self.assertFalse(status["physics_applied"])
        self.assertFalse(status["wet_race_enabled"])
        self.assertTrue(status["rain_laps"])

    def test_explicit_intensity_builds_v101_compatible_v40_schedule(self):
        report = self._rainy_report()
        config, status = prepare_live_rain_config_v315(
            self.plan.config, report, rain_intensity=0.6
        )
        self.assertIsInstance(config, LiveRainRaceConfigV315)
        self.assertTrue(status["physics_applied"])
        self.assertEqual(config.rain_by_lap, {
            row["lap"]: 0.6 for row in report["timeline"] if row["rainfall"] == "RAIN"
        })
        config.validate(self.plan.cars)
        result = simulate_event_driven_race_v101(self.plan.cars, config)
        wet_laps = set(status["rain_laps"])
        wet_rows = [row for row in result.physics_ledger if row.lap in wet_laps]
        self.assertEqual(len(wet_rows), 18 * len(wet_laps))
        self.assertTrue(all(
            any("Slick-only model" in warning for warning in row.warnings)
            for row in wet_rows
        ))

    def test_dry_timeline_does_not_enable_wet_physics(self):
        report = generate_race_weather_v292(
            "Abu Dhabi", self.plan.config.race_laps, 20261220, rain_override=False
        )
        config, status = prepare_live_rain_config_v315(
            self.plan.config, report, rain_intensity=0.6
        )
        self.assertIs(config, self.plan.config)
        self.assertFalse(status["physics_applied"])
        self.assertEqual(status["rain_laps"], [])

    def test_invalid_intensity_or_timeline_is_rejected(self):
        report = self._rainy_report()
        for value in (True, -0.1, 1.1, float("nan"), 10 ** 10000):
            with self.subTest(value=value):
                with self.assertRaises(LiveRainConfigErrorV315):
                    prepare_live_rain_config_v315(
                        self.plan.config, report, rain_intensity=value
                    )
        with self.assertRaises(LiveRainConfigErrorV315):
            prepare_live_rain_config_v315(
                self.plan.config, {**report, "timeline": report["timeline"][:-1]},
                rain_intensity=0.5,
            )


if __name__ == "__main__":
    unittest.main()
