"""V429 — regression tests for fail-closed stable lateral classification."""
import unittest

from V393.track_frame_duel_geometry_v393 import (
    _turn_sign_v393, audit_track_frame_duel_v393,
)
from V415.test_three_circuit_duel_probes_v415 import (
    IDS, curvature_rows, load_v406_duel_candidate_v415, make_probe_run,
)
from V429.stable_duel_side_v429 import audit_stable_duel_side_v429


class V429StableDuelSideTests(unittest.TestCase):
    def test_abu_dhabi_coarse_side_is_stable_but_refined_transition_is_rejected(self):
        track = load_v406_duel_candidate_v415("Abu Dhabi")
        offsets = (6.0, 10.0, 20.0, 30.0, 36.0)
        candidates = []
        for station, signed in curvature_rows(track):
            signs = tuple(_turn_sign_v393(track, station + offset) for offset in offsets)
            if signs[0] != 0 and all(value == signs[0] for value in signs):
                candidates.append((station, signed, signs[0]))
        self.assertTrue(candidates)
        station, _, turn_sign = max(candidates, key=lambda row: abs(row[1]))
        lengths = {cid: 4.5 for cid in IDS}
        widths = {cid: 2.0 for cid in IDS}

        for side in ("inside", "outside"):
            for step, expected in ((2.0, True), (1.0, False)):
                run = make_probe_run(track, station, turn_sign, side, sample_step_s=step)
                audit = audit_track_frame_duel_v393(
                    run, track, attacker_id="C00", defender_id="C01",
                    vehicle_length_m_by_car=lengths, vehicle_width_m_by_car=widths,
                )
                result = audit_stable_duel_side_v429(audit)
                self.assertEqual(result.accepted, expected, (side, step, result))
                self.assertGreater(result.checked_overlap_frames, 0)
                if expected:
                    self.assertEqual(result.inside_car_id, "C00" if side == "inside" else "C01")
                else:
                    self.assertIn(result.reason, (
                        "TURN_DIRECTION_NOT_STABLE_DURING_OVERLAP",
                        "INSIDE_CAR_NOT_STABLE_DURING_OVERLAP",
                    ))


if __name__ == "__main__":
    unittest.main()
