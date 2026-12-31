import unittest

from V116.f1_simplified_engine_inputs_v116 import load_driver_profiles_v116
from V283.isolated_driver_chrono_experiment_v283 import (
    build_isolated_driver_chrono_experiment_v283,
    run_isolated_driver_chrono_v283,
)


class IsolatedDriverChronoExperimentV283Tests(unittest.TestCase):
    def test_runs_one_reproducible_isolated_sample_for_each_of_18_drivers(self):
        result = build_isolated_driver_chrono_experiment_v283()
        self.assertEqual(result["version"], "V283")
        self.assertEqual(result["sample"]["driver_count"], 18)
        self.assertEqual(result["sample"]["laps_per_driver"], 10)
        self.assertEqual(result["sample"]["total_isolated_driver_laps"], 180)
        self.assertEqual(len(result["drivers"]), 18)
        self.assertEqual({row["driver"] for row in result["drivers"]},
                         {profile.driver for profile in load_driver_profiles_v116()})
        for row in result["drivers"]:
            self.assertEqual(len(row["lap_times_s"]), 10)
            self.assertEqual(row["finish_position"], 1)
            self.assertEqual(sum(row["driving_mode_laps"].values()), 10)
            self.assertEqual(row["control"]["decoy_offset_s_per_lap"], 10.0)
            self.assertEqual(row["calibration_status"], "EXPLORATORY_NOT_FROZEN")
            self.assertFalse("seconds_per_rating_point" in row)

    def test_same_target_and_seed_reproduce_identical_lap_times(self):
        driver = load_driver_profiles_v116()[0].driver
        first = run_isolated_driver_chrono_v283(driver)
        second = run_isolated_driver_chrono_v283(driver)
        self.assertEqual(first["lap_times_s"], second["lap_times_s"])
        self.assertEqual(first["elapsed_10_laps_s"], second["elapsed_10_laps_s"])

    def test_rejects_non_official_driver(self):
        with self.assertRaisesRegex(ValueError, "official 18 drivers"):
            run_isolated_driver_chrono_v283("Not an official driver")


if __name__ == "__main__":
    unittest.main(verbosity=2)
