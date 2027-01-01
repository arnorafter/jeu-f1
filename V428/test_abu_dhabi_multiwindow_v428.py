"""V428 — Abu Dhabi turn-window stability audit and two-car duel probes.

QA only: V406 centreline, unchanged V393/V404/V413. A short local
curvature candidate is not accepted unless the turn direction remains stable
through the full longitudinal-overlap span of the duel.
"""
import unittest

from V393.track_frame_duel_geometry_v393 import (
    _turn_sign_v393, audit_track_frame_duel_v393,
)
from V413.continuous_duel_acceptance_v413 import audit_continuous_duel_acceptance_v413
from V415.test_three_circuit_duel_probes_v415 import (
    IDS, curvature_rows, load_v406_duel_candidate_v415, make_probe_run,
)


class V428AbuDhabiWindowAuditTests(unittest.TestCase):
    def test_full_duel_span_filter_and_inside_outside_probes(self):
        track = load_v406_duel_candidate_v415("Abu Dhabi")
        broad_offsets = (6.0, 10.0, 20.0, 30.0, 36.0)
        local_offsets = (1.0, 2.0, 4.0, 8.0, 12.0)

        def stable_candidates(offsets):
            rows = []
            for station, signed in curvature_rows(track):
                signs = tuple(_turn_sign_v393(track, station + offset) for offset in offsets)
                if signs[0] != 0 and all(value == signs[0] for value in signs):
                    rows.append((station, signed, signs[0]))
            return sorted(rows, key=lambda row: abs(row[1]), reverse=True)

        # Broad window is the existing V417 acceptance condition: same turn
        # direction across the entire side-by-side portion of the synthetic duel.
        broad = stable_candidates(broad_offsets)
        self.assertTrue(broad, "Abu Dhabi must retain its established stable window")
        primary = broad[0]

        # A second short-local candidate is not automatically a second usable
        # turn: explicitly prove whether it stays stable across the actual duel.
        local = stable_candidates(local_offsets)
        secondary = next((
            row for row in local
            if min(abs(row[0] - primary[0]),
                   track.circuit_length_m - abs(row[0] - primary[0])) >= 150.0
            and not all(
                _turn_sign_v393(track, row[0] + offset) == row[2]
                for offset in broad_offsets
            )
        ), None)
        self.assertIsNotNone(
            secondary,
            "Expected to retain a distinct short-local candidate that fails the full-span stability check",
        )

        lengths = {cid: 4.5 for cid in IDS}
        widths = {cid: 2.0 for cid in IDS}
        results = []
        for side in ("inside", "outside"):
            run = make_probe_run(track, primary[0], primary[2], side, sample_step_s=1.0)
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
            expected_inside = "C00" if side == "inside" else "C01"
            side_by_side = [frame for frame in audit.frames if frame.longitudinal_overlap]
            self.assertTrue(side_by_side, f"{side}: no side-by-side phase")
            self.assertTrue(all(frame.inside_car_id == expected_inside for frame in side_by_side))
            self.assertEqual(audit.overlap_count, 0)
            self.assertTrue(gate.accepted)
            self.assertEqual(gate.swept_audit.unresolved_interval_count, 0)
            self.assertTrue(all(
                frame.attacker_track_edge_margin_m is None
                and frame.defender_track_edge_margin_m is None
                for frame in audit.frames
            ), "No local width profile exists; edge margins must remain unknown")
            results.append({
                "station_m": round(primary[0], 1), "side": side,
                "sampled_overlaps": audit.overlap_count,
                "swept_clear": gate.swept_audit.certified_clear_interval_count,
                "unresolved": gate.swept_audit.unresolved_interval_count,
                "V413": gate.accepted,
            })

        secondary_signs = tuple(
            _turn_sign_v393(track, secondary[0] + offset) for offset in broad_offsets
        )
        self.assertFalse(
            all(value == secondary_signs[0] and value != 0 for value in secondary_signs),
            "The secondary local candidate must remain rejected across the full duel span",
        )
        print({
            "V428_ABU_DHABI": results,
            "SECOND_LOCAL_CANDIDATE": {
                "station_m": round(secondary[0], 1),
                "turn_signs_across_duel_span": secondary_signs,
                "decision": "REJECTED_NOT_STABLE_ACROSS_FULL_DUEL_OVERLAP",
            },
            "track_edge_margins": "UNKNOWN_NO_LOCAL_WIDTH_PROFILE",
        })


if __name__ == "__main__":
    unittest.main()
