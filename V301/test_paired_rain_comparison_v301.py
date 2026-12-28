import csv
import unittest
from pathlib import Path

from f1_driver_ai_v51 import DriverProfileV51
from f1_race_physics_v40 import CircuitProfile, Weather
from f1_integrated_race_engine_v91 import PitPlanV91, RaceCarV91, RaceConfigV91
from V292.procedural_race_weather_v292 import generate_race_weather_v292
from V301.paired_rain_comparison_v301 import (
    CALIBRATION_STATUS, RainComparisonErrorV301, run_paired_rain_comparison_v301,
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


def controlled_config(cars):
    return RaceConfigV91(
        race_laps=4,
        circuit=CircuitProfile("V301 paired rain comparison", 5.0),
        weather=Weather(air_temp_c=22.0, track_temp_c=30.0, rain_intensity=0.0),
        pit_lane_loss_s=18.0,
        pit_plans=tuple(PitPlanV91(2, car.car_id, "Soft") for car in cars),
        seed=20261219,
    )


class PairedRainComparisonV301Tests(unittest.TestCase):
    def test_explicit_zero_control_and_relative_deltas(self):
        cars = official_cars()
        timeline = generate_race_weather_v292("Abu Dhabi", 4, 2942026, rain_override=True)
        report = run_paired_rain_comparison_v301(
            cars, controlled_config(cars), timeline,
            scenario_intensities=(0.0, 0.25, 0.5, 0.75),
        )
        self.assertEqual(report["version"], "V301")
        self.assertEqual(report["calibration_status"], CALIBRATION_STATUS)
        self.assertTrue(report["control_is_not_a_dry_weather_baseline"])
        self.assertTrue(report["control_intensity_was_explicitly_supplied"])
        self.assertFalse(report["production_parameters_changed"])
        self.assertFalse(report["track_wetness_converted"])
        self.assertFalse(report["wet_compounds_enabled"])
        self.assertEqual(report["scenario_count"], 4)

        control = report["scenarios"][0]
        self.assertTrue(control["is_zero_intensity_control"])
        for section in ("rainy_laps", "dry_laps", "overall"):
            self.assertTrue(all(
                value in (0, 0.0, None)
                for value in self._flatten(control["delta_vs_zero_intensity_control"][section])
            ))

        moderate = report["scenarios"][2]
        self.assertFalse(moderate["is_zero_intensity_control"])
        self.assertGreater(
            moderate["delta_vs_zero_intensity_control"]["rainy_laps"]["physics"]["mean_tyre_physics_delta_s"],
            0.0,
        )
        self.assertEqual(control["coverage"], moderate["coverage"])

    def test_requires_explicit_zero_control(self):
        cars = official_cars()
        timeline = generate_race_weather_v292("Abu Dhabi", 4, 2942026, rain_override=True)
        with self.assertRaisesRegex(RainComparisonErrorV301, "explicit 0.0"):
            run_paired_rain_comparison_v301(
                cars, controlled_config(cars), timeline,
                scenario_intensities=(0.25, 0.5, 0.75),
            )

    @staticmethod
    def _flatten(value):
        if isinstance(value, dict):
            result = []
            for item in value.values():
                result.extend(PairedRainComparisonV301Tests._flatten(item))
            return result
        return [value]


if __name__ == "__main__":
    unittest.main()
