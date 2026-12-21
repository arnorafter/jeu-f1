import json
import unittest

from V152.f1_ferrari_driver_chrono_experiment_v152 import build_ferrari_driver_chrono_experiment_v152


class FerrariDriverChronoExperimentTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.report = build_ferrari_driver_chrono_experiment_v152()

    def test_three_official_ferrari_drivers_same_conditions(self):
        rows = self.report["drivers"]
        self.assertEqual(len(rows), 3)
        self.assertEqual(len({row["driver"] for row in rows}), 3)
        self.assertTrue(all(len(row["lap_times_s"]) == 10 for row in rows))
        self.assertTrue(self.report["controls"]["same_car_base_chrono"])
        self.assertTrue(self.report["controls"]["same_weather"])

    def test_all_drivers_complete_two_compounds(self):
        self.assertTrue(all(row["pit_stops"] == 1 for row in self.report["drivers"]))

    def test_print_experimental_chrono_table(self):
        print("V152_FERRARI_DRIVER_CHRONO_EXPERIMENT=" + json.dumps(self.report, ensure_ascii=False))

    def test_experiment_does_not_change_production(self):
        self.assertEqual(self.report["calibration_status"], "EXPLORATORY_NOT_FROZEN")
        self.assertFalse(self.report["production_changes"])


if __name__ == "__main__":
    unittest.main()
