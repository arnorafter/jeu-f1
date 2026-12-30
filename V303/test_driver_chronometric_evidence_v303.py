import unittest

from V114.f1_new_game_setup_v114 import DRIVER_ATTRIBUTES
from V171.f1_driver_circuit_source_audit_v171 import DIRECT_TRAITS
from V303.driver_chronometric_evidence_v303 import (
    audit_driver_chronometric_evidence_v303,
    build_new_game_readiness_v303,
)


class DriverChronometricEvidenceV303Tests(unittest.TestCase):
    def test_distinguishes_12_general_attributes_from_six_direct_chrono_traits(self):
        report = audit_driver_chronometric_evidence_v303()
        self.assertEqual(report["game_driver_count"], 18)
        self.assertEqual(report["general_profile_attribute_count"], 12)
        self.assertIn("F1_Profils_18_pilotes_ROSTER_ACTUEL_16-12-2026.csv", report["general_profile_source"])
        self.assertFalse(report["contextual_rankings_are_direct_chrono_scores"])
        self.assertEqual(report["general_profile_attributes"], list(DRIVER_ATTRIBUTES))
        self.assertEqual(report["direct_chronometric_trait_count"], 6)
        self.assertEqual(report["direct_chronometric_traits"], list(DIRECT_TRAITS))
        self.assertFalse(report["direct_scores_present_in_general_roster"])
        self.assertFalse(report["direct_scores_joined_to_game_roster"])
        self.assertEqual(report["prior_calibration_status"], "non_validated_exploratory")
        self.assertFalse(report["prior_calibration_eligible_as_six_trait_source"])
        self.assertIn("Bloc1_socle_chronometrique_pilotes_V4.xlsx", report["prior_calibration_reference"])

    def test_preserves_exact_telemetry_coverage_and_no_qualification_scope(self):
        report = audit_driver_chronometric_evidence_v303()
        self.assertEqual(report["telemetry_circuit_coverage"], {
            "circuits": 18, "continuous": 13, "aggregate_only": 3, "no_telemetry": 2,
        })
        self.assertFalse(report["qualification_characteristic_started"])
        self.assertFalse(report["seconds_calibration_permitted"])

    def test_readiness_lists_driver_pace_as_missing_and_keeps_launch_closed(self):
        report = build_new_game_readiness_v303()
        checks = {item["key"]: item for item in report["checks"]}
        self.assertEqual(checks["driver_pace"]["status"], "missing")
        self.assertIn("FP/FM/VR/VL/AP/AM", checks["driver_pace"]["detail"])
        self.assertEqual(report["missing_categories"], ["driver_pace", "incident_policy"])
        self.assertFalse(report["ready_for_simulation"])
        self.assertFalse(report["simulation_started"])
        self.assertEqual(report["readiness_overlay_version"], "V303")

    def test_does_not_change_frozen_coefficients_or_production(self):
        report = audit_driver_chronometric_evidence_v303()
        self.assertFalse(report["production_changes"])
        self.assertFalse(report["frozen_coefficients_changed"])
        self.assertEqual(report["status"], "missing_approved_source")


if __name__ == "__main__":
    unittest.main()
