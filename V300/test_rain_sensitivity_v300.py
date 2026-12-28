import csv
import unittest
from pathlib import Path

from f1_driver_ai_v51 import DriverProfileV51
from f1_race_physics_v40 import CircuitProfile, Weather
from f1_integrated_race_engine_v91 import PitPlanV91, RaceCarV91, RaceConfigV91
from V292.procedural_race_weather_v292 import generate_race_weather_v292
from V300.rain_sensitivity_v300 import (
    CALIBRATION_STATUS, RainSensitivityErrorV300, run_rain_sensitivity_v300,
)

ROOT = Path(__file__).resolve().parents[1]
ROSTER = ROOT / "V91" / "V53_official_driver_roster.csv"


def official_cars():
    with ROSTER.open(encoding="utf-8-sig", newline="") as stream:
        rows = list(csv.DictReader(stream))
    return [
        RaceCarV91(
            car_id=f"CAR-{i:02d}", profile=DriverProfileV51.from_mapping(row),
            base_lap_time_s=91.0 + (i % 6) * 0.04, initial_fuel_kg=110.0,
            starting_compound="Medium", crew_skill=70, pace_variation_s=0.0,
        )
        for i, row in enumerate(rows, 1)
    ]


def dry_config(cars):
    return RaceConfigV91(
        race_laps=4,
        circuit=CircuitProfile("V300 isolated sensitivity test", 5.0),
        weather=Weather(air_temp_c=22.0, track_temp_c=30.0, rain_intensity=0.0),
        pit_lane_loss_s=18.0,
        pit_plans=tuple(PitPlanV91(2, car.car_id, "Soft") for car in cars),
        seed=20261219,
    )


class RainSensitivityV300Tests(unittest.TestCase):
    def test_explicit_scenarios_are_separate_and_fully_covered(self):
        cars = official_cars()
        config = dry_config(cars)
        timeline = generate_race_weather_v292("Abu Dhabi", 4, 2942026, rain_override=True)
        report = run_rain_sensitivity_v300(
            cars, config, timeline, scenario_intensities=(0.25, 0.5, 0.75)
        )
        self.assertEqual(report["calibration_status"], CALIBRATION_STATUS)
        self.assertEqual(report["calibration_status"], "EXPLORATORY_NOT_APPROVED")
        self.assertFalse(report["production_parameters_changed"])
        self.assertFalse(report["track_wetness_converted"])
        self.assertFalse(report["wet_compounds_enabled"])
        self.assertEqual(report["rainfall_schedule_source"], "V292 RAIN/NONE labels only")
        self.assertFalse(report["temperature_timeline_applied"])
        self.assertFalse(report["wind_timeline_applied"])
        self.assertEqual(report["base_weather"]["air_temp_c"], 22.0)
        self.assertEqual(report["base_weather"]["track_temp_c"], 30.0)
        self.assertTrue(report["scenario_intensities_are_not_approved_defaults"])
        self.assertEqual([x["rain_intensity_input"] for x in report["scenarios"]], [0.25, 0.5, 0.75])
        for scenario in report["scenarios"]:
            self.assertEqual(scenario["coverage"]["physics_ledger_rows"], 72)
            self.assertEqual(scenario["coverage"]["lap_standing_rows"], 72)
            self.assertEqual(scenario["coverage"]["final_standings"], 18)
            self.assertTrue(scenario["rain_laps"])
        self.assertEqual(config.weather.rain_intensity, 0.0)
        self.assertEqual(config.rain_by_lap, {})

    def test_rejects_missing_duplicate_or_invalid_scenario_values(self):
        cars = official_cars()
        timeline = generate_race_weather_v292("Abu Dhabi", 4, 2942026, rain_override=True)
        for values in ((), (0.5, 0.5), (True,), (float("nan"),), (1.01,)):
            with self.subTest(values=values):
                with self.assertRaises(RainSensitivityErrorV300):
                    run_rain_sensitivity_v300(
                        cars, dry_config(cars), timeline, scenario_intensities=values
                    )

    def test_rejects_non_official_grid_and_bad_timeline(self):
        cars = official_cars()
        timeline = generate_race_weather_v292("Abu Dhabi", 4, 2942026, rain_override=True)
        with self.assertRaisesRegex(RainSensitivityErrorV300, "18-car"):
            run_rain_sensitivity_v300(
                cars[:-1], dry_config(cars[:-1]), timeline, scenario_intensities=(0.5,)
            )
        broken = [dict(row) for row in timeline["timeline"]]
        broken[1]["lap"] = 4
        with self.assertRaisesRegex(RainSensitivityErrorV300, "contiguous"):
            run_rain_sensitivity_v300(
                cars, dry_config(cars), broken, scenario_intensities=(0.5,)
            )


if __name__ == "__main__":
    unittest.main()
