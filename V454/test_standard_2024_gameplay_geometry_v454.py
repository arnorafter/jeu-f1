"""V454 tests: all 18 game cars use one common 2024-style baseline."""
import unittest

from V450.vehicle_wheel_geometry_manifest_v450 import validate_wheel_geometry_manifest_v450
from V454.standard_2024_gameplay_geometry_v454 import (
    WHEELBASE_M,
    WHEEL_TRACK_M,
    build_standard_2024_gameplay_wheel_records_v454,
)


class V454Tests(unittest.TestCase):
    def setUp(self):
        self.ids = tuple(f"CAR_{i:02d}" for i in range(18))

    def test_builds_one_common_geometry_for_all_18_cars(self):
        records = build_standard_2024_gameplay_wheel_records_v454(self.ids)
        self.assertEqual(len(records), 18)
        self.assertEqual({r.wheelbase_m for r in records}, {WHEELBASE_M})
        self.assertEqual({r.wheel_track_m for r in records}, {WHEEL_TRACK_M})
        accepted = validate_wheel_geometry_manifest_v450(self.ids, records)
        self.assertEqual(set(accepted.wheelbase_m_by_car.values()), {3.6})
        self.assertEqual(set(accepted.wheel_track_m_by_car.values()), {2.0})

    def test_rejects_roster_that_is_not_exactly_18_unique_cars(self):
        with self.assertRaises(ValueError):
            build_standard_2024_gameplay_wheel_records_v454(self.ids[:-1])
        with self.assertRaises(ValueError):
            build_standard_2024_gameplay_wheel_records_v454(self.ids[:-1] + (self.ids[0],))


if __name__ == "__main__":
    unittest.main(verbosity=2)
