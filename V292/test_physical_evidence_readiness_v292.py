"""Tests for the V292 18-car physical evidence readiness matrix."""
import unittest

from V228.f1_vehicle_physical_characteristics_register_v228 import (
    ALL_PHYSICAL_FIELDS, FORCE_FIELDS, MOTION_FIELDS,
    build_vehicle_physical_register_v228,
)
from V229.f1_validated_physical_evidence_v229 import (
    UNITS, ingest_approved_physical_evidence_v229,
)
from V292.physical_evidence_readiness_v292 import (
    build_physical_evidence_readiness_v292,
)


class PhysicalEvidenceReadinessV292Tests(unittest.TestCase):
    def test_reports_all_18_cars_and_every_missing_physical_field(self):
        report = build_physical_evidence_readiness_v292()
        self.assertEqual(report["car_count"], 18)
        self.assertEqual(report["required_field_count_per_car"], 13)
        self.assertEqual(report["total_evidence_gaps"], 18 * len(ALL_PHYSICAL_FIELDS))
        self.assertEqual(report["total_evidence_gaps"], 234)
        self.assertEqual(report["motion_ready_car_count"], 0)
        self.assertEqual(report["force_ready_car_count"], 0)
        self.assertEqual(report["fully_calibrated_car_count"], 0)
        self.assertEqual(sum(row["missing_field_count"] for row in report["cars"]), 234)
        self.assertFalse(report["governance"]["physical_values_estimated"])

    def test_recognises_only_complete_approved_motion_fixture(self):
        register = build_vehicle_physical_register_v228()
        car_id = register["cars"][0]["car_id"]
        evidence = []
        for field, value in (
            ("max_accel_mps2", 12.0),
            ("max_brake_mps2", 30.0),
            ("max_speed_kmh", 340.0),
            ("response_s", 0.35),
        ):
            evidence.append({
                "car_id": car_id, "field": field, "value": value,
                "unit": UNITS[field], "source_kind": "manufacturer_specification",
                "source_reference": "TEST FIXTURE ONLY — not a technical source",
                "source_date": "2026-12-01", "approval_status": "approved",
            })
        enriched = ingest_approved_physical_evidence_v229(evidence, register)
        report = build_physical_evidence_readiness_v292(enriched)
        first = report["cars"][0]
        self.assertTrue(first["motion_ready"])
        self.assertFalse(first["force_ready"])
        self.assertEqual(report["motion_ready_car_count"], 1)
        self.assertEqual(report["fully_calibrated_car_count"], 0)

    def test_rejects_a_value_without_approved_evidence(self):
        register = build_vehicle_physical_register_v228()
        register["cars"][0]["physical_characteristics"]["max_speed_kmh"] = 340.0
        with self.assertRaises(ValueError):
            build_physical_evidence_readiness_v292(register)

    def test_rejects_evidence_without_a_value(self):
        register = build_vehicle_physical_register_v228()
        register["cars"][0]["evidence"]["max_speed_kmh"] = {
            "unit": "km/h", "approval_status": "approved"
        }
        with self.assertRaises(ValueError):
            build_physical_evidence_readiness_v292(register)

    def test_rejects_wrong_car_count_and_duplicate_ids(self):
        register = build_vehicle_physical_register_v228()
        with self.assertRaises(ValueError):
            build_physical_evidence_readiness_v292({"cars": register["cars"][:-1]})
        duplicate = build_vehicle_physical_register_v228()
        duplicate["cars"][1]["car_id"] = duplicate["cars"][0]["car_id"]
        with self.assertRaises(ValueError):
            build_physical_evidence_readiness_v292(duplicate)


if __name__ == "__main__":
    unittest.main()
