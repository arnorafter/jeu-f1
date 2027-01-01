"""V444 — Zandvoort provisional-width QA and refined outside-duel regression."""
import unittest

from V393.track_frame_duel_geometry_v393 import audit_track_frame_duel_v393, _turn_sign_v393
from V413.continuous_duel_acceptance_v413 import audit_continuous_duel_acceptance_v413
from V415.test_three_circuit_duel_probes_v415 import curvature_rows, make_probe_run, IDS
from V444.zandvoort_provisional_corridor_v444 import (
    HALF_ASSUMED_WIDTH_M, QUALITY_STATUS, load_zandvoort_provisional_corridor_v444,
)


class ZandvoortProvisionalCorridorV444Tests(unittest.TestCase):
    def test_corridor_is_explicitly_provisional_and_never_production_certified(self):
        result = load_zandvoort_provisional_corridor_v444()
        self.assertEqual(result.quality_status, QUALITY_STATUS)
        self.assertEqual(result.reference_year, 2015)
        self.assertEqual(result.official_length_m, 4259.0)
        self.assertEqual(result.corner_count, 14)
        self.assertEqual(result.direction, "CLOCKWISE")
        self.assertEqual(result.default_laps, 72)
        self.assertLessEqual(result.source_length_difference_m, 5.0)
        self.assertFalse(result.production_track_limits_certified)
        self.assertGreater(len(result.geometry.points), 50)
        self.assertTrue(all(p.width_left_m == HALF_ASSUMED_WIDTH_M
                            and p.width_right_m == HALF_ASSUMED_WIDTH_M
                            for p in result.geometry.points))

    def test_refined_outside_duel_is_clear_inside_provisional_corridor(self):
        result = load_zandvoort_provisional_corridor_v444()
        track = result.geometry
        candidates = []
        for station, signed in curvature_rows(track):
            signs = tuple(_turn_sign_v393(track, station + offset)
                          for offset in (6.0, 10.0, 20.0, 30.0, 36.0))
            if signs[0] != 0 and all(value == signs[0] for value in signs):
                candidates.append((station, signed, signs[0]))
        self.assertTrue(candidates)
        station, _, turn_sign = max(candidates, key=lambda row: abs(row[1]))
        run = make_probe_run(track, station, turn_sign, "outside", sample_step_s=0.5)
        lengths = {cid: 4.5 for cid in IDS}
        widths = {cid: 2.0 for cid in IDS}
        audit = audit_track_frame_duel_v393(
            run, track, attacker_id="C00", defender_id="C01",
            vehicle_length_m_by_car=lengths, vehicle_width_m_by_car=widths,
        )
        gate = audit_continuous_duel_acceptance_v413(
            audit, vehicle_length_m_by_car=lengths, vehicle_width_m_by_car=widths,
            sampled_candidate_accepted=True, max_subdivisions=4096,
        )
        self.assertTrue(gate.accepted)
        self.assertTrue(gate.swept_fully_certified_clear)
        self.assertEqual(gate.swept_audit.unresolved_interval_count, 0)
        self.assertTrue(all(frame.attacker_within_track and frame.defender_within_track
                            for frame in audit.frames))
        self.assertTrue(all(frame.attacker_track_edge_margin_m is not None
                            and frame.defender_track_edge_margin_m is not None
                            for frame in audit.frames))


if __name__ == "__main__":
    unittest.main(verbosity=2)
