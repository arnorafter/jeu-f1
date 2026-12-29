import unittest

from V174.six_feature_geometry_v174 import SIX_FEATURE_GEOMETRY_V174
from V307.circuit_empirical_demand_v307 import CIRCUIT_DEMAND_V307
from V310.six_feature_geometry_telemetry_crosswalk_v310 import (
    FEATURE_FIELDS, SIX_FEATURE_CROSSWALK_V310,
    validate_six_feature_crosswalk_v310,
)


class TestSixFeatureCrosswalkV310(unittest.TestCase):
    def test_exact_18_gp_crosswalk(self):
        self.assertEqual(len(SIX_FEATURE_CROSSWALK_V310), 18)
        self.assertEqual({r["gp"] for r in SIX_FEATURE_CROSSWALK_V310},
                         {r["gp"] for r in CIRCUIT_DEMAND_V307})
        self.assertEqual({r["geometry_source_gp"] for r in SIX_FEATURE_CROSSWALK_V310},
                         {r["circuit"] for r in SIX_FEATURE_GEOMETRY_V174})

    def test_six_geometry_candidate_fields_per_gp(self):
        for row in SIX_FEATURE_CROSSWALK_V310:
            self.assertEqual(set(row["feature_lengths_m"]), set(FEATURE_FIELDS))
            self.assertEqual(len(row["feature_lengths_m"]), 6)
            self.assertEqual(row["geometry_candidate_status"],
                             "GEOMETRY_DERIVED_CANDIDATE_NOT_VALIDATED")

    def test_telemetry_missing_values_remain_missing(self):
        for row in SIX_FEATURE_CROSSWALK_V310:
            if row["telemetry_kind"] == "geometry_only":
                self.assertIsNone(row["telemetry_valid_samples"])
                self.assertIsNone(row["brake_active_time_pct"])
                self.assertIsNone(row["brake_active_distance_pct"])
                self.assertIsNone(row["full_throttle_time_pct"])
                self.assertIsNone(row["full_throttle_distance_pct"])
            elif row["telemetry_kind"] == "aggregate":
                self.assertIsNone(row["brake_active_distance_pct"])
                self.assertIsNone(row["full_throttle_distance_pct"])

    def test_no_seconds_or_coefficients_are_generated(self):
        for row in SIX_FEATURE_CROSSWALK_V310:
            self.assertNotIn("pilot_delta_s", row)
            self.assertNotIn("coefficient", row)
            self.assertTrue(row["telemetry_and_geometry_are_separate"])

    def test_full_validation(self):
        validate_six_feature_crosswalk_v310()


if __name__ == "__main__":
    unittest.main()
