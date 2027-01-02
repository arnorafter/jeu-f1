"""V401 — Hockenheim GPS candidate through sampled and swept duel audits."""
import unittest

from V377.lateral_motion_v377 import LateralMotionRunV377, LateralMotionSampleV377
from V394.track_geometry_loader_v394 import load_track_geometry_v394
from V395.track_aware_overtake_v395 import run_track_aware_overtake_v395
from V402.swept_world_duel_v402 import audit_swept_world_duel_v402
from V404.swept_rectangles_v404 import audit_swept_rectangles_v404

IDS = tuple(f"C{i:02d}" for i in range(18))
TIMES = (0.0, 2.0, 4.0, 6.0, 8.0)


def make_source(length, start_distance_m=92.0):
    shift = start_distance_m - 92.0
    attacker = tuple(x + shift for x in (92.0, 106.0, 120.0, 136.0, 150.0))
    defender = tuple(x + shift for x in (100.0, 110.0, 120.0, 130.0, 140.0))
    rows = {}
    for index, cid in enumerate(IDS):
        if cid == "C00":
            distances = attacker
        elif cid == "C01":
            distances = defender
        else:
            distances = tuple(300.0 + index * 50.0 + i * 5.0 for i in range(len(TIMES)))
        rows[cid] = tuple(LateralMotionSampleV377(t, d, 180.0, 0.0)
                          for t, d in zip(TIMES, distances))
    return LateralMotionRunV377(length, rows)


class V401HockenheimTests(unittest.TestCase):
    def run_scenario(self, scenario_id):
        loaded = load_track_geometry_v394("Hockenheim", allow_unvalidated=True)
        return run_track_aware_overtake_v395(
            make_source(loaded.geometry.circuit_length_m),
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

    def test_candidate_remains_blocked_from_production_loader(self):
        with self.assertRaises(ValueError):
            load_track_geometry_v394("Hockenheim")
        loaded = load_track_geometry_v394("Hockenheim", allow_unvalidated=True)
        self.assertEqual(loaded.quality_status,
                         "candidate_duel_geometry_passed_pending_runtime_validation")
        self.assertEqual(len(loaded.geometry.points), 914)
        self.assertEqual(len(loaded.width_left_m_by_point), 914)
        self.assertEqual(len(loaded.width_right_m_by_point), 914)

    def test_inside_clearance_and_swept_interval_status(self):
        result = self.run_scenario("inside_pass_clearance")
        self.assertTrue(result.contact_free)
        self.assertFalse(result.candidate_accepted)  # wheelbase/track geometry is not supplied
        self.assertEqual(result.geometry_audit.overlap_count, 0)
        self.assertTrue(all(f.attacker_within_track and f.defender_within_track
                            for f in result.geometry_audit.frames))
        swept = audit_swept_world_duel_v402(
            result.geometry_audit,
            vehicle_length_m_by_car={cid: 4.5 for cid in IDS},
            vehicle_width_m_by_car={cid: 2.0 for cid in IDS},
        )
        self.assertEqual(len(swept.intervals), len(TIMES) - 1)
        self.assertEqual(swept.certified_clear_interval_count + swept.unresolved_interval_count,
                         len(TIMES) - 1)
        self.assertGreater(swept.unresolved_interval_count, 0)
        # V395 acceptance must match its continuous V404 rectangle proof.
        self.assertEqual(
            result.candidate_accepted,
            result.scenario_run.accepted
            and result.geometry_audit.overlap_count == 0
            and result.swept_geometry_audit.unresolved_interval_count == 0
            and result.track_limits_sampled_clear is True,
        )
        self.assertEqual(
            result.swept_geometry_audit,
            audit_swept_rectangles_v404(
                result.geometry_audit,
                vehicle_length_m_by_car={cid: 4.5 for cid in IDS},
                vehicle_width_m_by_car={cid: 2.0 for cid in IDS},
                max_subdivisions=4096,
            ),
        )
        print({
            "sampled_overlaps": result.geometry_audit.overlap_count,
            "swept_certified_clear": swept.certified_clear_interval_count,
            "swept_unresolved": swept.unresolved_interval_count,
            "intervals": [{
                "t0": row.start_time_s, "t1": row.end_time_s,
                "min_relative_distance_m": round(row.minimum_relative_centre_distance_m, 3),
                "radius_sum_m": round(row.conservative_radius_sum_m, 3),
                "certified_clear": row.certified_clear,
            } for row in swept.intervals],
        })

    def test_outside_pass_keeps_attacker_on_outside(self):
        result = self.run_scenario("outside_pass_clearance")
        self.assertTrue(result.contact_free)
        self.assertEqual(result.geometry_audit.overlap_count, 0)
        side_by_side = [f for f in result.geometry_audit.frames if f.longitudinal_overlap]
        self.assertTrue(side_by_side)
        # Frames before lateral separation are legitimately unresolved:
        # identical racing lines do not establish an inside/outside pair.
        resolved_side_by_side = [f for f in side_by_side if f.inside_car_id is not None]
        unresolved_same_line = [f for f in side_by_side if f.inside_car_id is None]
        self.assertTrue(resolved_side_by_side)
        self.assertTrue(all(f.inside_car_id == "C01" and f.outside_car_id == "C00"
                            for f in resolved_side_by_side))
        self.assertTrue(all(f.outside_car_id is None for f in unresolved_same_line))
        self.assertTrue(all(f.attacker_within_track and f.defender_within_track
                            for f in result.geometry_audit.frames))
        self.assertIsNone(result.track_limits_sampled_clear)
        self.assertFalse(result.candidate_accepted)
        # Backward-compatible alias must not imply a continuous edge proof.
        self.assertEqual(result.track_limits_clear, result.track_limits_sampled_clear)
        self.assertEqual(
            result.candidate_accepted,
            result.scenario_run.accepted
            and result.geometry_audit.overlap_count == 0
            and result.swept_geometry_audit.unresolved_interval_count == 0
            and result.track_limits_clear is not False,
        )
        print({
            "V401_HOCKENHEIM_OUTSIDE_CONTINUOUS_GATE": {
                "sampled_overlaps": result.geometry_audit.overlap_count,
                "swept_clear": result.swept_geometry_audit.certified_clear_interval_count,
                "swept_unresolved": result.swept_geometry_audit.unresolved_interval_count,
                "track_limits_sampled_clear": result.track_limits_sampled_clear,
                "candidate_accepted": result.candidate_accepted,
            }
        })

    def test_narrow_inside_pass_is_rejected_by_sampled_geometry(self):
        result = self.run_scenario("inside_pass")
        self.assertFalse(result.contact_free)
        self.assertFalse(result.candidate_accepted)
        self.assertEqual(result.geometry_audit.overlap_count, 1)
        self.assertTrue(all(f.attacker_within_track and f.defender_within_track
                            for f in result.geometry_audit.frames))


if __name__ == "__main__":
    unittest.main(verbosity=2)
