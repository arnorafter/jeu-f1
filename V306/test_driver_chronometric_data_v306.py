import unittest

from V306.driver_chronometric_data_v306 import (
    DRIVER_RATINGS, EXPECTED_DRIVERS, FEATURES, V4_COEFFICIENTS,
    validate_driver_ratings,
)


class TestValidatedDriverChronometricData(unittest.TestCase):
    def test_complete_roster(self):
        self.assertEqual(len(DRIVER_RATINGS), 18)
        self.assertEqual(tuple(DRIVER_RATINGS), EXPECTED_DRIVERS)

    def test_six_direct_ratings_per_driver(self):
        self.assertEqual(len(FEATURES), 6)
        self.assertTrue(all(len(values) == 6 for values in DRIVER_RATINGS.values()))

    def test_exact_v4_coefficients(self):
        self.assertEqual(set(V4_COEFFICIENTS), set(FEATURES))
        self.assertEqual(V4_COEFFICIENTS["FP"], 0.0001268812288339789)
        self.assertEqual(V4_COEFFICIENTS["FM"], 0.0002399424392287812)
        self.assertEqual(V4_COEFFICIENTS["VR"], 0.00007414772727272728)
        self.assertEqual(V4_COEFFICIENTS["VL"], 0.0005163842518237808)
        self.assertEqual(V4_COEFFICIENTS["AP"], 0.0003967187099746298)
        self.assertEqual(V4_COEFFICIENTS["AM"], 0.0001288801883206473)

    def test_validation(self):
        validate_driver_ratings()


if __name__ == "__main__":
    unittest.main()
