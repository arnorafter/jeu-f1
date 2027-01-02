"""V415 — inside/outside two-car probes on the three V406 circuit candidates.

Motion is synthetic and used only to exercise the same V393/V404/V413 duel
calculation. No track-edge pass is possible because V406 has no local width
profiles; every edge-margin result must remain unknown.
"""
import math
import unittest

from V377.lateral_motion_v377 import LateralMotionRunV377, LateralMotionSampleV377
from V393.track_frame_duel_geometry_v393 import audit_track_frame_duel_v393, _turn_sign_v393
from V404.swept_rectangles_v404 import audit_swept_rectangles_v404
from V413.continuous_duel_acceptance_v413 import audit_continuous_duel_acceptance_v413
from V415.three_circuit_duel_adapter_v415 import SUPPORTED_CIRCUITS, load_v406_duel_candidate_v415

IDS = tuple(f"C{i:02d}" for i in range(18))
TIMES = (0.0, 2.0, 4.0, 6.0, 8.0)


def curvature_rows(track):
    rows = []
    points = track.points
    for i, point in enumerate(points):
        a, c = points[(i - 1) % len(points)], points[(i + 1) % len(points)]
        ab = math.hypot(point.x_m - a.x_m, point.y_m - a.y_m)
        bc = math.hypot(c.x_m - point.x_m, c.y_m - point.y_m)
        ac = math.hypot(c.x_m - a.x_m, c.y_m - a.y_m)
        cross = ((point.x_m-a.x_m)*(c.y_m-point.y_m)
                 - (point.y_m-a.y_m)*(c.x_m-point.x_m))
        denom = ab * bc * ac
        if denom > 1e-8:
            signed = 2.0 * cross / denom
            rows.append((point.distance_m, signed))
    return rows


def make_probe_run(track, station_m, turn_sign, pass_side, sample_step_s=2.0):
    """Build a reproducible 18-car probe, optionally subdividing the same keyframes."""
    if sample_step_s <= 0 or abs(8.0 / sample_step_s - round(8.0 / sample_step_s)) > 1e-9:
        raise ValueError("sample_step_s must divide the eight-second probe duration")
    side = -turn_sign if pass_side == "inside" else turn_sign
    key_times = TIMES
    attacker_offsets = (0.0, side * 3.4, side * 3.4, side * 3.4, 0.0)
    attacker_distances = tuple(station_m + d for d in (-8.0, 6.0, 20.0, 36.0, 50.0))
    defender_distances = tuple(station_m + d for d in (0.0, 10.0, 20.0, 30.0, 40.0))
    times = tuple(round(i * sample_step_s, 9) for i in range(round(8.0 / sample_step_s) + 1))

    def interpolate(values, timestamp):
        segment = min(int(timestamp // 2.0), len(key_times) - 2)
        ratio = (timestamp - key_times[segment]) / 2.0
        return values[segment] + ratio * (values[segment + 1] - values[segment])

    samples = {}
    for index, cid in enumerate(IDS):
        if cid == "C00":
            distances = tuple(interpolate(attacker_distances, t) for t in times)
            offsets = tuple(interpolate(attacker_offsets, t) for t in times)
        elif cid == "C01":
            distances = tuple(interpolate(defender_distances, t) for t in times)
            offsets = (0.0,) * len(times)
        else:
            start = station_m + 1200.0 + index * 180.0
            distances = tuple(start + t * 5.0 for t in times)
            offsets = (0.0,) * len(times)
        samples[cid] = tuple(
            LateralMotionSampleV377(t, d % track.circuit_length_m, 180.0, off)
            for t, d, off in zip(times, distances, offsets)
        )
    return LateralMotionRunV377(track.circuit_length_m, samples)


class V415ThreeCircuitDuelTests(unittest.TestCase):
    def test_all_three_sources_load_without_fabricated_widths(self):
        for name in SUPPORTED_CIRCUITS:
            with self.subTest(circuit=name):
                track = load_v406_duel_candidate_v415(name)
                self.assertGreater(len(track.points), 50)
                self.assertTrue(all(p.width_left_m is None and p.width_right_m is None
                                    for p in track.points))
                self.assertGreater(track.circuit_length_m, 4000.0)

    def test_zandvoort_outside_refines_same_motion_without_relaxing_gate(self):
        track = load_v406_duel_candidate_v415("Zandvoort")
        candidates = []
        for station, signed in curvature_rows(track):
            signs = tuple(_turn_sign_v393(track, station + offset)
                          for offset in (6.0, 10.0, 20.0, 30.0, 36.0))
            if signs[0] != 0 and all(value == signs[0] for value in signs):
                candidates.append((station, signed, signs[0]))
        self.assertTrue(candidates, "Zandvoort requires a stable same-direction turn window")
        station, _, turn_sign = max(candidates, key=lambda row: abs(row[1]))
        coarse = make_probe_run(track, station, turn_sign, "outside", sample_step_s=2.0)
        refined = make_probe_run(track, station, turn_sign, "outside", sample_step_s=0.5)
        dimensions_l = {cid: 4.5 for cid in IDS}
        dimensions_w = {cid: 2.0 for cid in IDS}
        coarse_audit = audit_track_frame_duel_v393(
            coarse, track, attacker_id="C00", defender_id="C01",
            vehicle_length_m_by_car=dimensions_l, vehicle_width_m_by_car=dimensions_w)
        refined_audit = audit_track_frame_duel_v393(
            refined, track, attacker_id="C00", defender_id="C01",
            vehicle_length_m_by_car=dimensions_l, vehicle_width_m_by_car=dimensions_w)
        coarse_gate = audit_continuous_duel_acceptance_v413(
            coarse_audit, vehicle_length_m_by_car=dimensions_l,
            vehicle_width_m_by_car=dimensions_w, sampled_candidate_accepted=True,
            max_subdivisions=4096)
        refined_gate = audit_continuous_duel_acceptance_v413(
            refined_audit, vehicle_length_m_by_car=dimensions_l,
            vehicle_width_m_by_car=dimensions_w, sampled_candidate_accepted=True,
            max_subdivisions=4096)
        self.assertFalse(coarse_gate.accepted, "coarse Zandvoort outside probe must remain blocked")
        self.assertEqual(coarse_gate.swept_audit.unresolved_interval_count, 1)
        self.assertTrue(refined_gate.sampled_contact_free)
        self.assertTrue(refined_gate.swept_fully_certified_clear,
                        "same piecewise-linear motion should certify after temporal subdivision")
        self.assertTrue(refined_gate.accepted, "V413 remains mandatory; only evidence resolution changed")
        self.assertEqual(refined_gate.swept_audit.unresolved_interval_count, 0)
        self.assertTrue(all(frame.attacker_track_edge_margin_m is None
                            and frame.defender_track_edge_margin_m is None
                            for frame in refined_audit.frames),
                        "temporal refinement must not invent track-edge widths")

    def test_separated_stable_windows_keep_fail_closed_duel_geometry(self):
        results = []
        for name in SUPPORTED_CIRCUITS:
            track = load_v406_duel_candidate_v415(name)
            candidates = []
            for station, signed in curvature_rows(track):
                signs = tuple(_turn_sign_v393(track, station + offset)
                              for offset in (6.0, 10.0, 20.0, 30.0, 36.0))
                if signs[0] != 0 and all(value == signs[0] for value in signs):
                    candidates.append((station, signed, signs[0]))
            candidates.sort(key=lambda row: abs(row[1]), reverse=True)
            selected = []
            for candidate in candidates:
                station = candidate[0]
                if all(min(abs(station - prior[0]),
                           track.circuit_length_m - abs(station - prior[0])) >= 350.0
                       for prior in selected):
                    selected.append(candidate)
                if len(selected) == 2:
                    break
            self.assertTrue(selected,
                            f"{name} must supply at least one stable turn window")
            for sector_index, (station, signed, turn_sign) in enumerate(selected, start=1):
                for pass_side in ("inside", "outside"):
                    run = make_probe_run(track, station, turn_sign, pass_side,
                                         sample_step_s=1.0)
                    lengths = {cid: 4.5 for cid in IDS}
                    widths = {cid: 2.0 for cid in IDS}
                    audit = audit_track_frame_duel_v393(
                        run, track, attacker_id="C00", defender_id="C01",
                        vehicle_length_m_by_car=lengths, vehicle_width_m_by_car=widths)
                    gate = audit_continuous_duel_acceptance_v413(
                        audit, vehicle_length_m_by_car=lengths,
                        vehicle_width_m_by_car=widths,
                        sampled_candidate_accepted=(audit.overlap_count == 0),
                        max_subdivisions=1024)
                    swept = gate.swept_audit
                    self.assertEqual(gate.accepted,
                                     audit.overlap_count == 0 and swept.unresolved_interval_count == 0)
                    self.assertTrue(all(frame.attacker_track_edge_margin_m is None
                                        and frame.defender_track_edge_margin_m is None
                                        for frame in audit.frames))
                    results.append((name, sector_index, round(station, 1), pass_side,
                                    audit.overlap_count, swept.certified_clear_interval_count,
                                    swept.unresolved_interval_count, gate.accepted))
        print({"V417_MULTI_SECTOR_SYNTHETIC_DUELS_NO_EDGE_CERTIFICATION": results})
        self.assertGreaterEqual(len(results), 6)
        self.assertLessEqual(len(results), 12)

    def test_inside_and_outside_duels_use_the_same_v393_v404_v413_calculation(self):
        results = []
        for name in SUPPORTED_CIRCUITS:
            track = load_v406_duel_candidate_v415(name)
            curves = curvature_rows(track)
            candidates = []
            for station, signed in curves:
                local_signs = tuple(
                    _turn_sign_v393(track, station + offset)
                    for offset in (6.0, 10.0, 20.0, 30.0, 36.0)
                )
                if local_signs[0] != 0 and all(value == local_signs[0] for value in local_signs):
                    candidates.append((station, signed, local_signs[0]))
            self.assertTrue(candidates, f"{name} has no stable same-direction duel window")
            station, signed, turn_sign = max(candidates, key=lambda row: abs(row[1]))
            turn_name = "left" if turn_sign > 0 else "right"
            for pass_side in ("inside", "outside"):
                run = make_probe_run(track, station, turn_sign, pass_side)
                audit = audit_track_frame_duel_v393(
                    run, track, attacker_id="C00", defender_id="C01",
                    vehicle_length_m_by_car={cid: 4.5 for cid in IDS},
                    vehicle_width_m_by_car={cid: 2.0 for cid in IDS},
                )
                swept = audit_swept_rectangles_v404(
                    audit,
                    vehicle_length_m_by_car={cid: 4.5 for cid in IDS},
                    vehicle_width_m_by_car={cid: 2.0 for cid in IDS},
                    max_subdivisions=4096,
                )
                gate = audit_continuous_duel_acceptance_v413(
                    audit,
                    vehicle_length_m_by_car={cid: 4.5 for cid in IDS},
                    vehicle_width_m_by_car={cid: 2.0 for cid in IDS},
                    sampled_candidate_accepted=(audit.overlap_count == 0),
                    max_subdivisions=4096,
                )
                side_by_side = [frame for frame in audit.frames if frame.longitudinal_overlap]
                self.assertTrue(side_by_side, f"{name}/{turn_name}/{pass_side}: no side-by-side frame")
                expected_inside = "C00" if pass_side == "inside" else "C01"
                self.assertTrue(all(frame.inside_car_id == expected_inside for frame in side_by_side),
                                f"{name}/{turn_name}/{pass_side}: wrong inside/outside classification")
                self.assertEqual(audit.overlap_count, 0, f"{name}/{turn_name}/{pass_side}: sampled overlap")
                self.assertEqual(
                    gate.accepted,
                    swept.unresolved_interval_count == 0,
                    f"{name}/{turn_name}/{pass_side}: V413 must reject every unresolved interval",
                )
                self.assertTrue(all(frame.attacker_track_edge_margin_m is None
                                    and frame.defender_track_edge_margin_m is None
                                    for frame in audit.frames),
                                f"{name}: width absence must remain unknown")
                results.append((name, turn_name, pass_side, audit.overlap_count,
                                swept.certified_clear_interval_count, swept.unresolved_interval_count,
                                gate.accepted))
        print({"V415_SYNTHETIC_DUEL_PROBES_NO_TRACK_EDGE_CERTIFICATION": results})
        self.assertEqual(len(results), 6)
        self.assertTrue(all(row[-1] == (row[-2] == 0) for row in results),
                        "V413 acceptance must match the continuous swept-clearance result")
        # Freeze the original coarse QA matrix; the dedicated refinement test
        # separately proves whether denser samples resolve Zandvoort outside.
        accepted = {(row[0], row[2]) for row in results if row[-1]}
        rejected = {(row[0], row[2], row[-2]) for row in results if not row[-1]}
        self.assertEqual(accepted, {
            ("Abu Dhabi", "inside"), ("Abu Dhabi", "outside"),
            ("Zandvoort", "inside"), ("Imola", "inside"), ("Imola", "outside"),
        })
        self.assertEqual(rejected, {("Zandvoort", "outside", 1)})


if __name__ == "__main__":
    unittest.main(verbosity=2)
