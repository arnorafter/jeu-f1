import unittest

from V114.f1_new_game_setup_v114 import OFFICIAL_GPS
from V130.f1_circuit_base_chrono_v130 import load_base_chrono_reference_v130
from V359.f1_speed_reference_readiness_audit_v359 import (
    build_speed_reference_readiness_audit_v359,
)


class SpeedReferenceReadinessAuditV359Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.audit = build_speed_reference_readiness_audit_v359()

    def test_audit_covers_exact_current_18_circuit_calendar(self):
        self.assertEqual(self.audit["official_circuit_count"], 18)
        self.assertEqual({row["gp"] for row in self.audit["circuits"]}, set(OFFICIAL_GPS))
        self.assertIn("Hockenheim", {row["gp"] for row in self.audit["circuits"]})
        self.assertIn("Nürburgring", {row["gp"] for row in self.audit["circuits"]})

    def test_four_speed_values_are_preserved_exactly(self):
        source = load_base_chrono_reference_v130()["method"]["segment_speed_reference_kmh"]
        self.assertEqual(self.audit["speed_reference_kmh"], source)
        self.assertEqual(
            self.audit["speed_reference_kmh"],
            {"slow": 139.15, "medium": 220, "fast": 279.8, "straight": 319.4},
        )
        self.assertTrue(self.audit["preservation"]["source_speed_values_changed"] is False)

    def test_source_is_explicitly_global_and_provisional(self):
        self.assertEqual(
            self.audit["speed_reference_status"], "provisional_distribution_only"
        )
        self.assertIn("Australia", self.audit["speed_reference_origin"])
        self.assertIn("Zandvoort", self.audit["speed_reference_origin"])
        self.assertTrue(self.audit["speed_reference_is_global_not_circuit_specific"])

    def test_missing_evidence_and_unvalidated_radius_model_are_flagged(self):
        evidence = self.audit["evidence_audit"]
        self.assertFalse(evidence["raw_gps_samples_embedded_in_v130_reference_json"])
        self.assertFalse(evidence["sample_counts_and_segment_assignment_records_embedded"])
        self.assertFalse(evidence["reproducible_averaging_calculation_embedded"])
        self.assertTrue(evidence["v132_radius_values_are_available"])
        self.assertFalse(evidence["v223_uses_radius_to_derive_speed"])
        self.assertTrue(evidence["v161_interpolates_between_successive_speed_points"])

    def test_per_circuit_geometry_distribution_is_reported(self):
        for row in self.audit["circuits"]:
            self.assertGreater(row["portion_count"], 0)
            self.assertAlmostEqual(
                sum(row["category_distance_share_pct"].values()), 100.0, delta=0.01
            )
            self.assertEqual(
                set(row["category_distance_m"]), {"slow", "medium", "fast", "straight"}
            )
            self.assertEqual(
                set(row["radius_range_m"]), {"slow", "medium", "fast", "straight"}
            )

    def test_audit_does_not_promote_profiles_or_modify_frozen_inputs(self):
        self.assertFalse(self.audit["readiness"]["production_ready"])
        self.assertGreaterEqual(len(self.audit["readiness"]["reason_codes"]), 5)
        for key in (
            "source_speed_values_changed",
            "geometry_changed",
            "lap_anchors_changed",
            "vehicle_coefficients_changed",
            "sporting_rules_changed",
        ):
            self.assertFalse(self.audit["preservation"][key])


if __name__ == "__main__":
    unittest.main(verbosity=2)
