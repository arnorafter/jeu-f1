import unittest
from dataclasses import fields

from V91.f1_integrated_race_engine_v91 import RaceStandingV91
from safety_car_spatial_readiness_v356 import (
    REQUIRED_SPATIAL_SEMANTICS,
    audit_spatial_readiness_v356,
)


class SpatialReadinessTestsV356(unittest.TestCase):
    def test_v91_standing_schema_is_audited(self):
        names = {item.name for item in fields(RaceStandingV91)}
        result = audit_spatial_readiness_v356(names)
        self.assertFalse(result.ready)
        self.assertEqual(result.available_fields, tuple(sorted(names)))
        self.assertEqual(result.missing_semantics, REQUIRED_SPATIAL_SEMANTICS)

    def test_lap_progress_is_not_spatial_position(self):
        result = audit_spatial_readiness_v356(
            {"lap", "completed_laps", "progress_laps", "elapsed_s"}
        )
        self.assertFalse(result.ready)
        self.assertIn("per-car position along the circuit in metres", result.missing_semantics)

    def test_missing_safety_car_motion_is_explicit(self):
        result = audit_spatial_readiness_v356({"car_id", "position", "elapsed_s"})
        self.assertIn("Safety Car position and timestamp", result.missing_semantics)
        self.assertIn("Safety Car speed or an approved speed schedule", result.missing_semantics)

    def test_audit_never_claims_physical_readiness(self):
        result = audit_spatial_readiness_v356(REQUIRED_SPATIAL_SEMANTICS)
        self.assertFalse(result.ready)
        self.assertTrue(result.conclusion.startswith("BLOCKED:"))

    def test_input_fields_are_deduplicated_and_sorted(self):
        result = audit_spatial_readiness_v356(["elapsed_s", "lap", "lap"])
        self.assertEqual(result.available_fields, ("elapsed_s", "lap"))


if __name__ == "__main__":
    unittest.main()
