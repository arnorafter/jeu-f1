import unittest
from dataclasses import replace

from V450.vehicle_wheel_geometry_manifest_v450 import VehicleWheelGeometryEvidenceV450
from V450.test_vehicle_wheel_geometry_manifest_v450 import IDS, records
from V451.strict_wheel_geometry_payload_v451 import validate_wheel_geometry_payload_v451


class V451Tests(unittest.TestCase):
    def test_valid_payload_preserves_roster_order(self):
        result = validate_wheel_geometry_payload_v451(IDS, records())
        self.assertEqual(result.roster_ids, IDS)
        self.assertEqual(tuple(result.wheelbase_m_by_car), IDS)

    def test_rejects_string_roster(self):
        with self.assertRaisesRegex(ValueError, "sequence"):
            validate_wheel_geometry_payload_v451("not-a-roster", records())

    def test_rejects_non_record_item(self):
        with self.assertRaisesRegex(ValueError, "unsupported record type"):
            validate_wheel_geometry_payload_v451(IDS, (object(),))

    def test_rejects_boolean_dimension(self):
        data = list(records())
        data[0] = replace(data[0], wheelbase_m=True)
        with self.assertRaisesRegex(ValueError, "numeric value"):
            validate_wheel_geometry_payload_v451(IDS, data)

    def test_rejects_string_dimension(self):
        data = list(records())
        data[0] = replace(data[0], wheel_track_m="1.8")
        with self.assertRaisesRegex(ValueError, "numeric value"):
            validate_wheel_geometry_payload_v451(IDS, data)

    def test_rejects_non_string_roster_id(self):
        bad_ids = (1,) + IDS[1:]
        with self.assertRaisesRegex(ValueError, "non-empty strings"):
            validate_wheel_geometry_payload_v451(bad_ids, records())


if __name__ == "__main__":
    unittest.main(verbosity=2)
