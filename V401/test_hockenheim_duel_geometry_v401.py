"""V401 — Hockenheim's GPS-passed candidate through the V393/V395 duel geometry."""
import unittest

from V377.lateral_motion_v377 import LateralMotionRunV377, LateralMotionSampleV377
from V394.track_geometry_loader_v394 import load_track_geometry_v394
from V395.track_aware_overtake_v395 import run_track_aware_overtake_v395
from V402.swept_world_duel_v402 import audit_swept_world_duel_v402

IDS = tuple(f"C{i:02d}" for i in range(18))
TIMES = (0.0, 2.0, 4.0, 6.0, 8.0)


def make_source(length):
    attacker = (92.0, 106.0, 120.0, 136.0, 150.0)
    defender = (100.0, 110.0, 120.0, 130.0, 140.0)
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
    def test_hockenheim_candidate_is_not_production_loadable_by_default(self):
        with self.assertRaises(ValueError):
            load_track_geometry_v394("Hockenheim")
        loaded = load_track_geometry_v394("Hockenheim", allow_unvalidated=True)
        self.assertEqual(loaded.quality_status, "candidate_duel_geometry_passed_pending_runtime_validation")
        self.assertEqual(len(loaded.geometry.points), 914)
        self.assertEqual(len(loaded.width_left_m_by_point), 914)
        self.assertEqual(len(loaded.width_right_m_by_point), 914)

    def test_hockenheim_candidate_runs_real_two_car_geometry_audit(self):
        loaded = load_track_geometry_v394("Hockenheim", allow_unvalidated=True)
        result = run_track_aware_overtake_v395(
            make_source(loaded.geometry.circuit_length_m),
            circuit_name="Hockenheim",
            scenario_id="inside_pass_clearance",
            attacker_id="C00", defender_id="C01",
            max_lateral_speed_mps_by_car={cid: 3.0 for cid in IDS},
            max_lateral_accel_mps2_by_car={cid: 5.0 for cid in IDS},
            vehicle_length_m_by_car={cid: 4.5 for cid in IDS},
            vehicle_width_m_by_car={cid: 2.0 for cid in IDS},
            envelope_radius_m=0.75,
            initial_attacker_deficit_m=8.0,
            maximum_side_by_side_gap_m=4.1,
            required_exit_lead_m=4.0,
            allow_unvalidated_geometry=True,
        )
        self.assertEqual(result.circuit.quality_status,
                         "candidate_duel_geometry_passed_pending_runtime_validation")
        self.assertEqual(result.geometry_audit.checked_timestamps, len(TIMES))
        self.assertEqual(result.geometry_audit.attacker_id, "C00")
        self.assertEqual(result.geometry_audit.defender_id, "C01")
        self.assertTrue(all(frame.attacker_within_track is not None
                            and frame.defender_within_track is not None
                            for frame in result.geometry_audit.frames))
        self.assertTrue(all(frame.attacker_track_edge_margin_m is not None
                            and frame.defender_track_edge_margin_m is not None
                            for frame in result.geometry_audit.frames))
        self.assertTrue(result.contact_free)
        self.assertTrue(result.candidate_accepted)
        self.assertEqual(result.geometry_audit.overlap_count, 0)
        self.assertTrue(all(frame.attacker_within_track and frame.defender_within_track for frame in result.geometry_audit.frames))
        swept = audit_swept_world_duel_v402(
            result.geometry_audit,
            vehicle_length_m_by_car={cid: 4.5 for cid in IDS},
            vehicle_width_m_by_car={cid: 2.0 for cid in IDS},
        )
        self.assertEqual(len(swept.intervals), len(TIMES) - 1)
        self.assertEqual(swept.certified_clear_interval_count + swept.unresolved_interval_count, len(TIMES) - 1)
        self.assertGreater(swept.unresolved_interval_count, 0)
        print({
            "swept_certified_clear_intervals": swept.certified_clear_interval_count,
            "swept_unresolved_intervals": swept.unresolved_interval_count,
            "swept_intervals": [{
                "index": row.interval_index,
                "start_s": row.start_time_s,
                "end_s": row.end_time_s,
                "minimum_relative_distance_m": round(row.minimum_relative_centre_distance_m, 3),
                "radius_sum_m": round(row.conservative_radius_sum_m, 3),
                "certified_clear": row.certified_clear,
            } for row in swept.intervals],
        })
            "contact_free": result.contact_free,
            "candidate_accepted": result.candidate_accepted,
            "overlap_count": result.geometry_audit.overlap_count,
            "attacker_within_track": [frame.attacker_within_track for frame in result.geometry_audit.frames],
            "defender_within_track": [frame.defender_within_track for frame in result.geometry_audit.frames],
            "min_attacker_edge_margin_m": min(frame.attacker_track_edge_margin_m for frame in result.geometry_audit.frames),
            "min_defender_edge_margin_m": min(frame.defender_track_edge_margin_m for frame in result.geometry_audit.frames),
            "frames": [{
                "time_s": frame.timestamp_s,
                "separation_margin_m": frame.separation_margin_m,
                "longitudinal_overlap": frame.longitudinal_overlap,
                "lateral_overlap": frame.lateral_overlap,
                "rectangles_overlap": frame.rectangles_overlap,
                "turn_direction": frame.turn_direction,
                "inside_car_id": frame.inside_car_id,
                "outside_car_id": frame.outside_car_id,
            } for frame in result.geometry_audit.frames],
        })


    def test_hockenheim_outside_pass_keeps_attacker_on_outside(self):
        loaded = load_track_geometry_v394("Hockenheim", allow_unvalidated=True)
        result = run_track_aware_overtake_v395(
            make_source(loaded.geometry.circuit_length_m),
            circuit_name="Hockenheim", scenario_id="outside_pass_clearance",
            attacker_id="C00", defender_id="C01",
            max_lateral_speed_mps_by_car={cid: 3.0 for cid in IDS},
            max_lateral_accel_mps2_by_car={cid: 5.0 for cid in IDS},
            vehicle_length_m_by_car={cid: 4.5 for cid in IDS},
            vehicle_width_m_by_car={cid: 2.0 for cid in IDS},
            envelope_radius_m=0.75, initial_attacker_deficit_m=8.0,
            maximum_side_by_side_gap_m=4.1, required_exit_lead_m=4.0,
            allow_unvalidated_geometry=True,
        )
        self.assertTrue(result.contact_free)
        self.assertEqual(result.geometry_audit.overlap_count, 0)
        side_by_side = [frame for frame in result.geometry_audit.frames if frame.longitudinal_overlap]
        self.assertTrue(side_by_side)
        self.assertTrue(all(frame.inside_car_id == "C01" and frame.outside_car_id == "C00" for frame in side_by_side))
        self.assertTrue(all(frame.attacker_within_track and frame.defender_within_track for frame in result.geometry_audit.frames))

    def test_hockenheim_rejects_narrow_inside_pass_that_clips_car_body(self):
        loaded = load_track_geometry_v394("Hockenheim", allow_unvalidated=True)
        result = run_track_aware_overtake_v395(
            make_source(loaded.geometry.circuit_length_m),
            circuit_name="Hockenheim", scenario_id="inside_pass",
            attacker_id="C00", defender_id="C01",
            max_lateral_speed_mps_by_car={cid: 3.0 for cid in IDS},
            max_lateral_accel_mps2_by_car={cid: 5.0 for cid in IDS},
            vehicle_length_m_by_car={cid: 4.5 for cid in IDS},
            vehicle_width_m_by_car={cid: 2.0 for cid in IDS},
            envelope_radius_m=0.75, initial_attacker_deficit_m=8.0,
            maximum_side_by_side_gap_m=4.1, required_exit_lead_m=4.0,
            allow_unvalidated_geometry=True,
        )
        self.assertFalse(result.contact_free)
        self.assertFalse(result.candidate_accepted)
        self.assertEqual(result.geometry_audit.overlap_count, 1)
        self.assertTrue(all(frame.attacker_within_track and frame.defender_within_track
                            for frame in result.geometry_audit.frames))

if __name__ == "__main__":
    unittest.main(verbosity=2)
