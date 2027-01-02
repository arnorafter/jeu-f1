"""V437 — practical provisional corridor QA for Abu Dhabi.

The 12 m corridor is explicitly provisional and uniform: it is not a measured
station-by-station FIA edge profile. It exists to let the two-car duel geometry
and edge-margin tests progress while better survey data remains optional.
"""
import json
import unittest
from dataclasses import replace
from pathlib import Path

from V393.track_frame_duel_geometry_v393 import (
    TrackGeometryV393, audit_track_frame_duel_v393,
)
from V413.continuous_duel_acceptance_v413 import audit_continuous_duel_acceptance_v413
from V415.test_three_circuit_duel_probes_v415 import IDS
from V429.stable_duel_side_v429 import audit_stable_duel_side_v429
from V432.test_abu_dhabi_osm_centerline_v432 import (
    DATA, make_probe_run, select_stable_windows, track_from_osm,
)

ROOT = Path(__file__).resolve().parents[1]
PROFILE = ROOT / "V437" / "abu_dhabi_provisional_corridor_v437.json"


def load_provisional_track():
    raw = json.loads(DATA.read_text(encoding="utf-8"))
    profile = json.loads(PROFILE.read_text(encoding="utf-8"))
    base = track_from_osm(raw["source"]["coordinates_lon_lat"], spacing_m=10.0)
    rows = profile["stations"]
    if len(rows) < 100:
        raise ValueError("V437 corridor profile is incomplete")
    points = []
    for point in base.points:
        station = min(rows, key=lambda row: abs(row["s_m"] - point.distance_m))
        points.append(replace(
            point,
            width_left_m=float(station["half_width_left_m"]),
            width_right_m=float(station["half_width_right_m"]),
        ))
    return TrackGeometryV393(base.circuit_length_m, tuple(points)), profile


class V437AbuDhabiProvisionalCorridorTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.track, cls.profile = load_provisional_track()
        cls.lengths = {cid: 4.5 for cid in IDS}
        cls.widths = {cid: 2.0 for cid in IDS}

    def test_profile_is_complete_closed_and_explicitly_provisional(self):
        self.assertEqual(self.profile["version"], "V437")
        self.assertEqual(self.profile["status"],
                         "PROVISIONAL_TEST_ONLY_NOT_MEASURED_TRACK_LIMITS")
        self.assertEqual(self.profile["width_assumption"]["total_nominal_width_m"], 12)
        self.assertGreaterEqual(len(self.profile["stations"]), 500)
        self.assertAlmostEqual(self.track.circuit_length_m, 5296.915, delta=0.1)
        self.assertTrue(all(p.width_left_m == 6.0 and p.width_right_m == 6.0
                            for p in self.track.points))

    def test_all_four_two_car_duel_probes_pass_with_positive_edge_margin(self):
        selected = select_stable_windows(self.track)
        self.assertEqual(len(selected), 2)
        results = []
        for window_index, (station, signed, turn_sign) in enumerate(selected, start=1):
            for side in ("inside", "outside"):
                run = make_probe_run(self.track, station, turn_sign, side,
                                     sample_step_s=1.0)
                audit = audit_track_frame_duel_v393(
                    run, self.track, attacker_id="C00", defender_id="C01",
                    vehicle_length_m_by_car=self.lengths,
                    vehicle_width_m_by_car=self.widths,
                )
                gate = audit_continuous_duel_acceptance_v413(
                    audit, vehicle_length_m_by_car=self.lengths,
                    vehicle_width_m_by_car=self.widths,
                    sampled_candidate_accepted=(audit.overlap_count == 0),
                    max_subdivisions=1024,
                )
                stable = audit_stable_duel_side_v429(audit)
                side_frames = [frame for frame in audit.frames
                               if frame.longitudinal_overlap]
                expected_inside = "C00" if side == "inside" else "C01"
                self.assertTrue(side_frames)
                self.assertEqual(audit.overlap_count, 0)
                self.assertTrue(gate.accepted)
                self.assertEqual(gate.swept_audit.unresolved_interval_count, 0)
                self.assertTrue(stable.accepted, stable.reason)
                self.assertEqual(stable.inside_car_id, expected_inside)
                self.assertTrue(all(frame.inside_car_id == expected_inside
                                    for frame in side_frames))
                self.assertTrue(all(frame.attacker_track_edge_margin_m is not None
                                    and frame.defender_track_edge_margin_m is not None
                                    for frame in side_frames))
                self.assertTrue(all(frame.attacker_within_track is True
                                    and frame.defender_within_track is True
                                    for frame in side_frames))
                self.assertTrue(all(frame.attacker_track_edge_margin_m > 0
                                    and frame.defender_track_edge_margin_m > 0
                                    for frame in side_frames))
                results.append((window_index, side, round(station, 1),
                                round(min(frame.attacker_track_edge_margin_m
                                          for frame in side_frames), 2)))
        self.assertEqual(len(results), 4)
        print({"V437_ABU_DHABI_PROVISIONAL_DUEL_QA": results})

    def test_provisional_edges_never_claim_official_track_limit_certification(self):
        prohibited = " ".join(self.profile["prohibited_use"]).lower()
        self.assertIn("official fia", prohibited)
        self.assertIn("measured local width", prohibited)
        self.assertIn("real-world off-track", prohibited)


if __name__ == "__main__":
    unittest.main(verbosity=2)
