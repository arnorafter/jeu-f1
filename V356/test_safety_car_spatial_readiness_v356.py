import unittest

from safety_car_spatial_readiness_v356 import (
    REQUIRED_SPATIAL_SEMANTICS,
    audit_spatial_readiness_v356,
)


# Exact fields read from the frozen RaceStandingV91 dataclass source.
V91_STANDING_FIELDS = {
    "lap", "completed_laps", "progress_laps", "position", "car_id",
    "driver", "team", "elapsed_s", "gap_to_leader_s", "last_lap_s",
    "rubber_remaining_percent", "compound", "fuel_remaining_kg",
    "pit_stops", "engine_health", "last_driving_mode",
}


class SpatialReadinessTestsV356(unittest.TestCase):
    def test_v91_standing_schema_is_audited(self):
        result = audit_spatial_readiness_v356(V91_STANDING_FIELDS)
        self.assertFalse(result.ready)
        self.assertEqual(result.available_fields, tuple(sorted(V91_STANDING_FIELDS)))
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
