"""V428 — Abu Dhabi: expand two-car synthetic duel coverage to a second turn window.

This is QA-only. It reuses V406 centreline and the unchanged V393/V404/V413
pipeline. The 150 m separation is a probe-selection spacing, not a track
measurement, width, collision threshold, or sporting rule.
"""
import unittest

from V393.track_frame_duel_geometry_v393 import audit_track_frame_duel_v393, _turn_sign_v393
from V413.continuous_duel_acceptance_v413 import audit_continuous_duel_acceptance_v413
from V415.test_three_circuit_duel_probes_v415 import (
    IDS, curvature_rows, load_v406_duel_candidate_v415, make_probe_run,
)


class V428AbuDhabiMultiWindowTests(unittest.TestCase):
    def test_two_separated_abu_dhabi_windows_inside_and_outside(self):
        track = load_v406_duel_candidate_v415("Abu Dhabi")
        candidates = []
        for station, signed in curvature_rows(track):
            # The V406 polyline is sparse: probe a tighter local interval around
            # each curvature sample rather than requiring 36 m of same-sign turn.
            # This changes candidate discovery only; V393/V404/V413 safety gates
            # and all vehicle dimensions remain untouched.
            signs = tuple(
                _turn_sign_v393(track, station + offset)
                for offset in (1.0, 2.0, 4.0, 8.0, 12.0)
            )
            if signs[0] != 0 and all(value == signs[0] for value in signs):
                candidates.append((station, signed, signs[0]))

        candidates.sort(key=lambda row: abs(row[1]), reverse=True)
        selected = []
        for candidate in candidates:
            station = candidate[0]
            if all(
                min(abs(station - prior[0]),
                    track.circuit_length_m - abs(station - prior[0])) >= 150.0
                for prior in selected
            ):
                selected.append(candidate)
            if len(selected) == 2:
                break

        self.assertEqual(
            len(selected), 2,
            "Abu Dhabi V406 must provide two stable windows separated by at least 150 m",
        )
        results = []
        lengths = {cid: 4.5 for cid in IDS}
        widths = {cid: 2.0 for cid in IDS}
        for window_index, (station, signed, turn_sign) in enumerate(selected, start=1):
            for side in ("inside", "outside"):
                run = make_probe_run(track, station, turn_sign, side, sample_step_s=1.0)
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
                side_by_side = [f for f in audit.frames if f.longitudinal_overlap]
                self.assertTrue(side_by_side, f"window {window_index}/{side}: no side-by-side phase")
                self.assertTrue(
                    all(f.inside_car_id == expected_inside for f in side_by_side),
                    f"window {window_index}/{side}: inside/outside classification mismatch",
                )
                self.assertEqual(audit.overlap_count, 0)
                self.assertTrue(gate.accepted, f"window {window_index}/{side}: V413 rejected")
                self.assertEqual(gate.swept_audit.unresolved_interval_count, 0)
                self.assertTrue(all(
                    f.attacker_track_edge_margin_m is None
                    and f.defender_track_edge_margin_m is None
                    for f in audit.frames
                ), "No station-by-station width profile exists; edge margins must stay unknown")
                results.append({
                    "window": window_index, "station_m": round(station, 1),
                    "turn_sign": turn_sign, "side": side,
                    "sampled_overlaps": audit.overlap_count,
                    "swept_clear": gate.swept_audit.certified_clear_interval_count,
                    "unresolved": gate.swept_audit.unresolved_interval_count,
                    "V413": gate.accepted,
                })
        print({"V428_ABU_DHABI_TWO_WINDOWS_SYNTHETIC_QA_ONLY": results})


if __name__ == "__main__":
    unittest.main()
