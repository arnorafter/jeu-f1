"""V403 — integrate V402 swept interval audit with Hockenheim's real centreline."""
import unittest

from V401.test_hockenheim_duel_geometry_v401 import IDS, make_source
from V394.track_geometry_loader_v394 import load_track_geometry_v394
from V395.track_aware_overtake_v395 import run_track_aware_overtake_v395
from V402.swept_world_duel_v402 import audit_swept_world_duel_v402
from V404.swept_rectangles_v404 import audit_swept_rectangles_v404


class V403HockenheimSweptIntegrationTests(unittest.TestCase):
    def run_scenario(self, scenario_id, start_distance_m=92.0):
        loaded = load_track_geometry_v394("Hockenheim", allow_unvalidated=True)
        return run_track_aware_overtake_v395(
            make_source(loaded.geometry.circuit_length_m, start_distance_m),
            circuit_name="Hockenheim", scenario_id=scenario_id,
            attacker_id="C00", defender_id="C01",
            max_lateral_speed_mps_by_car={cid: 3.0 for cid in IDS},
            max_lateral_accel_mps2_by_car={cid: 5.0 for cid in IDS},
            vehicle_length_m_by_car={cid: 4.5 for cid in IDS},
            vehicle_width_m_by_car={cid: 2.0 for cid in IDS},
            envelope_radius_m=0.75, initial_attacker_deficit_m=8.0,
            maximum_side_by_side_gap_m=4.1, required_exit_lead_m=4.0,
            allow_unvalidated_geometry=True,
        )

    def swept(self, result):
        return audit_swept_world_duel_v402(
            result.geometry_audit,
            vehicle_length_m_by_car={cid: 4.5 for cid in IDS},
            vehicle_width_m_by_car={cid: 2.0 for cid in IDS},
        )

    def test_hockenheim_clear_candidate_is_checked_between_all_five_frames(self):
        result = self.run_scenario("inside_pass_clearance")
        self.assertTrue(result.contact_free)
        swept = self.swept(result)
        self.assertEqual(len(swept.intervals), 4)
        self.assertEqual(swept.sampled_overlap_count, 0)
        self.assertEqual(
            swept.certified_clear_interval_count + swept.unresolved_interval_count, 4
        )
        self.assertTrue(all(row.end_time_s > row.start_time_s for row in swept.intervals))

    def test_hockenheim_narrow_candidate_remains_rejected_by_sampled_geometry(self):
        result = self.run_scenario("inside_pass")
        self.assertFalse(result.contact_free)
        swept = self.swept(result)
        self.assertEqual(swept.sampled_overlap_count, 1)
        self.assertGreaterEqual(swept.unresolved_interval_count, 1)

    def swept_rectangles(self, result, subdivisions=256):
        return audit_swept_rectangles_v404(
            result.geometry_audit,
            vehicle_length_m_by_car={cid: 4.5 for cid in IDS},
            vehicle_width_m_by_car={cid: 2.0 for cid in IDS},
            max_subdivisions=subdivisions,
        )

    def test_v404_oriented_rectangle_bound_is_applied_to_hockenheim_duel(self):
        result = self.run_scenario("inside_pass_clearance")
        swept = self.swept_rectangles(result)
        self.assertEqual(len(swept.intervals), 4)
        self.assertEqual(swept.certified_clear_interval_count + swept.unresolved_interval_count, 4)
        self.assertEqual(swept.sampled_overlap_count, result.geometry_audit.overlap_count)
        self.assertTrue(all(row.subdivisions == 256 for row in swept.intervals))
        print({"V404_HOCKENHEIM": [{"interval": row.interval_index, "sat_gap_m": round(row.minimum_midpoint_sat_gap_m, 4), "motion_bound_m": round(row.motion_bound_m, 4), "certified_clear": row.certified_clear} for row in swept.intervals], "clear": swept.certified_clear_interval_count, "unresolved": swept.unresolved_interval_count})

    def test_six_duel_profiles_across_four_hockenheim_sectors(self):
        scenarios = ("inside_pass", "inside_pass_clearance", "outside_pass",
                     "outside_pass_clearance", "side_by_side", "aborted_attempt")
        sector_starts = (350.0, 1350.0, 2450.0, 3550.0)
        checked = 0
        for start in sector_starts:
            for scenario_id in scenarios:
                with self.subTest(sector_start_m=start, scenario=scenario_id):
                    result = self.run_scenario(scenario_id, start)
                    swept = self.swept_rectangles(result)
                    self.assertEqual(len(swept.intervals), 4)
                    self.assertEqual(
                        swept.certified_clear_interval_count + swept.unresolved_interval_count, 4
                    )
                    self.assertEqual(swept.sampled_overlap_count,
                                     result.geometry_audit.overlap_count)
                    checked += 1
        self.assertEqual(checked, 24)
        print({"V404_HOCKENHEIM_MATRIX": {"scenarios": len(scenarios),
              "sector_starts_m": sector_starts, "duel_runs": checked}})

    def test_unresolved_swept_intervals_are_not_reported_as_collisions(self):
        result = self.run_scenario("inside_pass_clearance")
        swept = self.swept(result)
        self.assertEqual(swept.sampled_overlap_count, result.geometry_audit.overlap_count)
        self.assertEqual(swept.unresolved_interval_count + swept.certified_clear_interval_count,
                         len(swept.intervals))


if __name__ == "__main__":
    unittest.main(verbosity=2)
