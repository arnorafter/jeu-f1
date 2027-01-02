"""V450 tests: explicit source-backed wheel geometry, with synthetic QA fixtures only."""
import unittest

from V450.vehicle_wheel_geometry_manifest_v450 import (
    VehicleWheelGeometryEvidenceV450,
    validate_wheel_geometry_manifest_v450,
)

IDS = tuple(f"CAR{i:02d}" for i in range(18))


def records():
    return tuple(
        VehicleWheelGeometryEvidenceV450(
            car_id=car_id,
            wheelbase_m=3.6 + i * 0.01,
            wheel_track_m=1.6 + i * 0.005,
            issuing_body="Synthetic QA fixture",
            source_file=f"fixture-{car_id}.json",
            revision_date="QA-only",
            vehicle_specification=f"QA vehicle {car_id}",
            licence="test fixture only",
            sha256="a" * 64,
        )
        for i, car_id in enumerate(IDS)
    )


class V450Tests(unittest.TestCase):
    def test_accepts_complete_manifest_and_preserves_roster_order(self):
        result = validate_wheel_geometry_manifest_v450(IDS, records())
        self.assertEqual(tuple(result.wheelbase_m_by_car), IDS)
        self.assertEqual(tuple(result.wheel_track_m_by_car), IDS)
        self.assertEqual(len(result.evidence_by_car), 18)
        self.assertEqual(result.provenance, "SOURCE_BACKED_18_CAR_WHEEL_GEOMETRY_MANIFEST_V450")

    def test_rejects_missing_car(self):
        with self.assertRaisesRegex(ValueError, "exactly one"):
            validate_wheel_geometry_manifest_v450(IDS, records()[:-1])

    def test_rejects_duplicate_and_unknown_car(self):
        data = list(records())
        data[-1] = data[0]
        with self.assertRaisesRegex(ValueError, "duplicate"):
            validate_wheel_geometry_manifest_v450(IDS, data)
        data = list(records())
        data[-1] = VehicleWheelGeometryEvidenceV450(
            "OTHER", 3.6, 1.6, "issuer", "file", "date", "spec", "licence", "a" * 64
        )
        with self.assertRaisesRegex(ValueError, "outside"):
            validate_wheel_geometry_manifest_v450(IDS, data)

    def test_rejects_non_positive_or_non_finite_dimensions(self):
        data = list(records())
        item = data[0]
        data[0] = VehicleWheelGeometryEvidenceV450(
            item.car_id, float("nan"), item.wheel_track_m, item.issuing_body,
            item.source_file, item.revision_date, item.vehicle_specification,
            item.licence, item.sha256,
        )
        with self.assertRaisesRegex(ValueError, "finite and positive"):
            validate_wheel_geometry_manifest_v450(IDS, data)

    def test_rejects_missing_provenance_or_invalid_checksum(self):
        data = list(records())
        item = data[0]
        data[0] = VehicleWheelGeometryEvidenceV450(
            item.car_id, item.wheelbase_m, item.wheel_track_m, "", item.source_file,
            item.revision_date, item.vehicle_specification, item.licence, item.sha256,
        )
        with self.assertRaisesRegex(ValueError, "provenance"):
            validate_wheel_geometry_manifest_v450(IDS, data)
        data = list(records())
        item = data[0]
        data[0] = VehicleWheelGeometryEvidenceV450(
            item.car_id, item.wheelbase_m, item.wheel_track_m, item.issuing_body,
            item.source_file, item.revision_date, item.vehicle_specification,
            item.licence, "bad",
        )
        with self.assertRaisesRegex(ValueError, "SHA-256"):
            validate_wheel_geometry_manifest_v450(IDS, data)

    def test_rejects_duplicate_roster_ids(self):
        with self.assertRaisesRegex(ValueError, "18 distinct"):
            validate_wheel_geometry_manifest_v450(IDS[:-1] + (IDS[0],), records())


if __name__ == "__main__":
    unittest.main(verbosity=2)
