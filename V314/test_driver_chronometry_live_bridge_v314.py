import unittest
from dataclasses import dataclass
from V116.f1_simplified_engine_inputs_v116 import load_driver_profiles_v116
from V311.pilot_circuit_chrono_matrix_v311 import build_pilot_circuit_matrix_v311
from V314.driver_chronometry_live_bridge_v314 import apply_driver_chronometry_to_grid_v314

@dataclass(frozen=True)
class Profile:
    driver: str
@dataclass(frozen=True)
class Car:
    profile: Profile
    base_lap_time_s: float

class DriverChronometryLiveBridgeV314Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.profiles = load_driver_profiles_v116()
        cls.matrix = build_pilot_circuit_matrix_v311()

    def test_exact_18_driver_gp_mapping_and_single_per_lap_application(self):
        cars = tuple(Car(Profile(p.driver), 90.0) for p in self.profiles)
        adjusted, report = apply_driver_chronometry_to_grid_v314(cars, "Abu Dhabi", matrix=self.matrix)
        expected = {(r["driver"], r["game_gp"]): r["gp_cumulative_delta_s"] for r in self.matrix["pilot_circuit_chrono_matrix"]}
        self.assertEqual(len(adjusted), 18)
        self.assertEqual(report["driver_count"], 18)
        self.assertTrue(report["applied_once_to_base_lap_time"])
        self.assertTrue(report["per_lap_effect"])
        for car in adjusted:
            self.assertAlmostEqual(car.base_lap_time_s, 90.0 + expected[(car.profile.driver, "Abu Dhabi")], places=12)

    def test_different_gp_uses_its_own_circuit_exposure(self):
        cars = tuple(Car(Profile(p.driver), 90.0) for p in self.profiles)
        abu, _ = apply_driver_chronometry_to_grid_v314(cars, "Abu Dhabi", matrix=self.matrix)
        monza, _ = apply_driver_chronometry_to_grid_v314(cars, "Monza", matrix=self.matrix)
        self.assertNotEqual([x.base_lap_time_s for x in abu], [x.base_lap_time_s for x in monza])

    def test_diagnostic_provenance_and_frozen_inputs_are_explicit(self):
        cars = tuple(Car(Profile(p.driver), 90.0) for p in self.profiles)
        _, report = apply_driver_chronometry_to_grid_v314(cars, "Hockenheim", matrix=self.matrix)
        self.assertTrue(report["diagnostic_exposure_only"])
        self.assertTrue(report["explicit_opt_in_required"])
        self.assertFalse(report["frozen_scores_and_coefficients_modified"])

    def test_incomplete_or_duplicate_grid_is_rejected(self):
        cars = tuple(Car(Profile(p.driver), 90.0) for p in self.profiles)
        with self.assertRaises(ValueError):
            apply_driver_chronometry_to_grid_v314(cars[:-1], "Abu Dhabi", matrix=self.matrix)
        with self.assertRaises(ValueError):
            apply_driver_chronometry_to_grid_v314(cars[:-1] + (Car(cars[0].profile, 90.0),), "Abu Dhabi", matrix=self.matrix)

    def test_unverified_or_mixed_weather_exposure_is_rejected(self):
        cars = tuple(Car(Profile(p.driver), 90.0) for p in self.profiles)
        for gp in ("Bahreïn", "Belgique"):
            with self.subTest(gp=gp):
                with self.assertRaisesRegex(ValueError, "only verified-dry"):
                    apply_driver_chronometry_to_grid_v314(cars, gp, matrix=self.matrix)

    def test_invalid_gp_or_incomplete_matrix_is_rejected(self):
        cars = tuple(Car(Profile(p.driver), 90.0) for p in self.profiles)
        with self.assertRaises(ValueError):
            apply_driver_chronometry_to_grid_v314(cars, "Unknown", matrix=self.matrix)
        with self.assertRaises(ValueError):
            apply_driver_chronometry_to_grid_v314(cars, "Abu Dhabi", matrix={"version": "V311"})

if __name__ == "__main__":
    unittest.main()
