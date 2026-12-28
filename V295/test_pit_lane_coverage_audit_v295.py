"""V295 coverage audit tests: no fallback values and exact official calendar."""
import unittest

from V114.f1_new_game_setup_v114 import OFFICIAL_GPS
from V295.pit_lane_coverage_audit_v295 import audit_official_pit_lane_coverage_v295


class PitLaneCoverageAuditV295Tests(unittest.TestCase):
    def test_exact_18_gp_coverage_and_no_fallbacks_when_provider_is_partial(self):
        def provider(gp, *, years):
            if gp in ("Hockenheim", "Nürburgring"):
                raise ValueError("No valid lane_duration/stop_duration observations")
            return {"pit_lane_loss_s": 22.5, "pit_lane_source": {
                "sample_count": 4, "race_sessions": [{"year": 2025, "session_key": 123}],
                "skipped_years": [], "aggregation": "median(lane_duration - stop_duration)",
                "semantics": "pit_lane_transit_excluding_stationary_tyre_change_not_net_loss_vs_on_track",
            }}
        report = audit_official_pit_lane_coverage_v295(provider=provider, years=(2024, 2025))
        self.assertEqual(tuple(row["gp"] for row in report["grand_prix"]), OFFICIAL_GPS)
        self.assertEqual((report["grand_prix_count"], report["sourced_count"], report["unresolved_count"]), (18, 16, 2))
        self.assertFalse(report["ready_for_simulation"])
        self.assertFalse(report["values_are_fallbacks"])
        for row in report["grand_prix"]:
            if row["gp"] in ("Hockenheim", "Nürburgring"):
                self.assertEqual(row["status"], "unresolved")
                self.assertIsNone(row["pit_lane_transit_s"])
            else:
                self.assertEqual(row["status"], "sourced")
                self.assertEqual(row["pit_lane_transit_s"], 22.5)

    def test_invalid_provider_values_are_not_counted_as_sourced(self):
        def provider(gp, *, years):
            return {"pit_lane_loss_s": 0, "pit_lane_source": {"sample_count": 1}}
        report = audit_official_pit_lane_coverage_v295(provider=provider)
        self.assertEqual(report["sourced_count"], 0)
        self.assertEqual(report["unresolved_count"], 18)
        self.assertTrue(all(row["pit_lane_transit_s"] is None for row in report["grand_prix"]))

    def test_provenance_must_include_samples_and_approved_semantics(self):
        def provider(gp, *, years):
            return {"pit_lane_loss_s": 22.5, "pit_lane_source": {
                "sample_count": 0,
                "aggregation": "mean(lane_duration)",
                "semantics": "unknown",
            }}
        report = audit_official_pit_lane_coverage_v295(provider=provider)
        self.assertEqual(report["sourced_count"], 0)
        self.assertEqual(report["unresolved_count"], 18)
        self.assertTrue(all(row["pit_lane_transit_s"] is None for row in report["grand_prix"]))

    def test_unexpected_provider_failure_is_isolated_per_grand_prix(self):
        def provider(gp, *, years):
            if gp == "Monza":
                raise TypeError("provider transport shape changed")
            return {"pit_lane_loss_s": 22.5, "pit_lane_source": {
                "sample_count": 1,
                "aggregation": "median(lane_duration - stop_duration)",
                "semantics": "pit_lane_transit_excluding_stationary_tyre_change_not_net_loss_vs_on_track",
            }}
        report = audit_official_pit_lane_coverage_v295(provider=provider)
        monza = next(row for row in report["grand_prix"] if row["gp"] == "Monza")
        self.assertEqual(monza["status"], "unresolved")
        self.assertIsNone(monza["pit_lane_transit_s"])
        self.assertEqual(report["sourced_count"], 17)
        self.assertEqual(report["unresolved_count"], 1)

    def test_years_must_be_unique_and_supported(self):
        with self.assertRaises(ValueError):
            audit_official_pit_lane_coverage_v295(years=(2024, 2024))
        with self.assertRaises(ValueError):
            audit_official_pit_lane_coverage_v295(years=(2022,))


if __name__ == "__main__":
    unittest.main(verbosity=2)
