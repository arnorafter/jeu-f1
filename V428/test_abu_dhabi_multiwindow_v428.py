"""V428 — Abu Dhabi: sampling-resolution sensitivity of duel lateral classification.

The same synthetic keyframes are evaluated at 2 s and 1 s sampling. V413
remains a contact-only gate; passing it does not certify inside/outside when
the sampled local turn direction changes during the overlap.
"""
import unittest

from V393.track_frame_duel_geometry_v393 import (
    _turn_sign_v393, audit_track_frame_duel_v393,
)
from V413.continuous_duel_acceptance_v413 import audit_continuous_duel_acceptance_v413
from V415.test_three_circuit_duel_probes_v415 import (
    IDS, curvature_rows, load_v406_duel_candidate_v415, make_probe_run,
)


class V428AbuDhabiSamplingSensitivityTests(unittest.TestCase):
    def test_refined_sampling_exposes_turn_transition_in_duel_window(self):
        track = load_v406_duel_candidate_v415("Abu Dhabi")
        offsets = (6.0, 10.0, 20.0, 30.0, 36.0)
        candidates = []
        for station, signed in curvature_rows(track):
            signs = tuple(_turn_sign_v393(track, station + offset) for offset in offsets)
            if signs[0] != 0 and all(value == signs[0] for value in signs):
                candidates.append((station, signed, signs[0]))
        self.assertTrue(candidates, "Abu Dhabi must retain its established V417 stable window")
        station, _, turn_sign = max(candidates, key=lambda row: abs(row[1]))

        lengths = {cid: 4.5 for cid in IDS}
        widths = {cid: 2.0 for cid in IDS}
        results = []
        mismatch_found = False

        for side in ("inside", "outside"):
            expected_inside = "C00" if side == "inside" else "C01"
            audits = {}
            for step in (2.0, 1.0):
                run = make_probe_run(track, station, turn_sign, side, sample_step_s=step)
                audit = audit_track_frame_duel_v393(
                    run, track, attacker_id="C00", defender_id="C01",
                    vehicle_length_m_by_car=lengths, vehicle_width_m_by_car=widths,
                )
                gate = audit_continuous_duel_acceptance_v413(
                    audit, vehicle_length_m_by_car=lengths,
                    vehicle_width_m_by_car=widths,
                    sampled_candidate_accepted=(audit.overlap_count == 0),
                    max_subdivisions=1024,
                )
                side_by_side = [frame for frame in audit.frames if frame.longitudinal_overlap]
                self.assertTrue(side_by_side, f"{side}/{step}s: no side-by-side phase")
                self.assertEqual(audit.overlap_count, 0)
                self.assertTrue(gate.accepted, f"{side}/{step}s: contact-only V413 gate failed")
                self.assertEqual(gate.swept_audit.unresolved_interval_count, 0)
                mismatch = any(frame.inside_car_id != expected_inside for frame in side_by_side)
                audits[step] = (audit, gate, mismatch)
                results.append({
                    "side": side, "sample_step_s": step,
                    "overlap_count": audit.overlap_count,
                    "swept_unresolved": gate.swept_audit.unresolved_interval_count,
                    "inside_classification_mismatch": mismatch,
                })
            # V415's coarse 2 s probe is retained as historical evidence.
            self.assertFalse(audits[2.0][2], f"{side}: expected coarse V415 classification")
            mismatch_found = mismatch_found or audits[1.0][2]

        self.assertTrue(
            mismatch_found,
            "The 1 s subdivision must expose a turn-transition ambiguity hidden by the 2 s samples",
        )
        print({
            "V428_ABU_DHABI_SAMPLING_SENSITIVITY": results,
            "interpretation": "V413 certifies contact only; refined samples expose inside/outside ambiguity",
            "track_edge_margins": "UNKNOWN_NO_LOCAL_WIDTH_PROFILE",
        })


if __name__ == "__main__":
    unittest.main()
