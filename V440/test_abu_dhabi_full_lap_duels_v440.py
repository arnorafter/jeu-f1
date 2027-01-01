"""V440 — full-lap Abu Dhabi duel QA across all 16 approximate turn markers.

Turn markers are lap-fraction localization hints from Track Atlas, not FIA apex
stationing. Each test selects a nearby stable-curvature window matching the
published left/right label, then runs inside and outside two-car probes through
V393, V413 and V429 using the V437 provisional corridor. This is QA only.
"""
import json
import unittest
from pathlib import Path

from V393.track_frame_duel_geometry_v393 import (
    _turn_sign_v393, audit_track_frame_duel_v393,
)
from V413.continuous_duel_acceptance_v413 import audit_continuous_duel_acceptance_v413
from V415.test_three_circuit_duel_probes_v415 import (
    IDS, curvature_rows, make_probe_run,
)
from V429.stable_duel_side_v429 import audit_stable_duel_side_v429
from V432.test_abu_dhabi_osm_centerline_v432 import (
    DATA, track_from_osm,
)
from V437.test_abu_dhabi_provisional_corridor_v437 import load_provisional_track

ROOT = Path(__file__).resolve().parents[1]
PROFILE = ROOT / "V437" / "abu_dhabi_provisional_corridor_v437.json"
LENGTHS = {cid: 4.5 for cid in IDS}
WIDTHS = {cid: 2.0 for cid in IDS}
STABILITY_OFFSETS_M = (6.0, 10.0, 20.0, 30.0, 36.0)


def select_turn_window(track, marker):
    expected_sign = 1 if marker["direction"] == "left" else -1
    marker_station = float(marker["marker"]) * track.circuit_length_m
    candidates = []
    for station, signed in curvature_rows(track):
        if abs(station - marker_station) > 160.0:
            continue
        signs = tuple(_turn_sign_v393(track, station + offset)
                      for offset in STABILITY_OFFSETS_M)
        if all(value == expected_sign for value in signs):
            candidates.append((abs(station - marker_station), station, signed))
    if not candidates:
        raise AssertionError(
            f'T{marker["turn"]}: no stable {marker["direction"]} window '
            f'within 160 m of approximate marker {marker_station:.1f} m'
        )
    _, station, signed = min(candidates)
    return station, expected_sign, marker_station


class V440AbuDhabiFullLapDuelTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.track, cls.profile = load_provisional_track()
        cls.source = json.loads(DATA.read_text(encoding="utf-8"))
        cls.markers = cls.source["corner_metadata"]["markers"]

    def test_provisional_corridor_covers_the_complete_closed_lap(self):
        self.assertEqual(self.profile["status"],
                         "PROVISIONAL_TEST_ONLY_NOT_MEASURED_TRACK_LIMITS")
        self.assertEqual(len(self.markers), 16)
        self.assertGreaterEqual(len(self.track.points), 500)
        self.assertAlmostEqual(self.track.circuit_length_m, 5296.915, delta=0.1)
        self.assertEqual(self.track.points[0].distance_m, 0.0)
        self.assertTrue(all(
            p.width_left_m == 6.0 and p.width_right_m == 6.0
            for p in self.track.points
        ))
        self.assertTrue(all(
            b.distance_m > a.distance_m
            for a, b in zip(self.track.points, self.track.points[1:])
        ))
        # Every FIA-numbered turn has one supplementary, ordered lap-fraction marker.
        self.assertEqual([m["turn"] for m in self.markers], list(range(1, 17)))
        fractions = [m["marker"] for m in self.markers]
        self.assertEqual(fractions, sorted(fractions))
        self.assertTrue(all(0.0 < f < 1.0 for f in fractions))

    def test_all_16_turns_pass_inside_and_outside_duel_probes(self):
        results = []
        for marker in self.markers:
            with self.subTest(turn=marker["turn"]):
                station, turn_sign, marker_station = select_turn_window(
                    self.track, marker
                )
                for side in ("inside", "outside"):
                    run = make_probe_run(
                        self.track, station, turn_sign, side,
                        sample_step_s=0.5,
                    )
                    audit = audit_track_frame_duel_v393(
                        run, self.track, attacker_id="C00", defender_id="C01",
                        vehicle_length_m_by_car=LENGTHS,
                        vehicle_width_m_by_car=WIDTHS,
                    )
                    gate = audit_continuous_duel_acceptance_v413(
                        audit, vehicle_length_m_by_car=LENGTHS,
                        vehicle_width_m_by_car=WIDTHS,
                        sampled_candidate_accepted=(audit.overlap_count == 0),
                        max_subdivisions=4096,
                    )
                    stable = audit_stable_duel_side_v429(audit)
                    overlap_frames = [
                        f for f in audit.frames if f.longitudinal_overlap
                    ]
                    expected_inside = "C00" if side == "inside" else "C01"
                    self.assertTrue(overlap_frames, f"T{marker['turn']}/{side}: no overlap window")
                    self.assertEqual(audit.overlap_count, 0,
                                     f"T{marker['turn']}/{side}: rectangle overlap")
                    self.assertTrue(gate.accepted,
                                    f"T{marker['turn']}/{side}: V413 rejected; "
                                    f"unresolved={gate.swept_audit.unresolved_interval_count}")
                    self.assertEqual(gate.swept_audit.unresolved_interval_count, 0)
                    self.assertTrue(stable.accepted,
                                    f"T{marker['turn']}/{side}: {stable.reason}")
                    self.assertEqual(stable.inside_car_id, expected_inside)
                    self.assertTrue(all(
                        f.inside_car_id == expected_inside for f in overlap_frames
                    ))
                    self.assertTrue(all(
                        f.attacker_within_track is True
                        and f.defender_within_track is True
                        and f.attacker_track_edge_margin_m > 0
                        and f.defender_track_edge_margin_m > 0
                        for f in overlap_frames
                    ), f"T{marker['turn']}/{side}: provisional edge margin not positive")
                    results.append({
                        "turn": marker["turn"],
                        "direction": marker["direction"],
                        "marker_station_m": round(marker_station, 1),
                        "tested_station_m": round(station, 1),
                        "side": side,
                        "overlap_count": audit.overlap_count,
                        "swept_unresolved": gate.swept_audit.unresolved_interval_count,
                        "stable_inside": stable.inside_car_id,
                        "minimum_edge_margin_m": round(min(
                            min(f.attacker_track_edge_margin_m,
                                f.defender_track_edge_margin_m)
                            for f in overlap_frames
                        ), 2),
                    })
        self.assertEqual(len(results), 32)
        print({"V440_ABU_DHABI_ALL_16_TURNS_32_DUEL_PROBES": results})


if __name__ == "__main__":
    unittest.main(verbosity=2)
