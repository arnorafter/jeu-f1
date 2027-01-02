"""V405 — Nürburgring geometry and two-car duel reconnaissance.

Uses only the pinned V393 centreline and its supplied left/right widths.
Duel trajectories are synthetic probes; results are not race telemetry.
"""
import math
import unittest

from V394.track_geometry_loader_v394 import load_track_geometry_v394
from V377.lateral_motion_v377 import LateralMotionRunV377, LateralMotionSampleV377
from V401.test_hockenheim_duel_geometry_v401 import IDS, make_source
from V395.track_aware_overtake_v395 import run_track_aware_overtake_v395
from V404.swept_rectangles_v404 import audit_swept_rectangles_v404
from V413.continuous_duel_acceptance_v413 import audit_continuous_duel_acceptance_v413


def curvature_rows(points):
    rows = []
    n = len(points)
    for i, p in enumerate(points):
        a, b, c = points[(i-1) % n], p, points[(i+1) % n]
        ab = math.hypot(b.x_m-a.x_m, b.y_m-a.y_m)
        bc = math.hypot(c.x_m-b.x_m, c.y_m-b.y_m)
        ac = math.hypot(c.x_m-a.x_m, c.y_m-a.y_m)
        cross = ((b.x_m-a.x_m)*(c.y_m-b.y_m)
                 - (b.y_m-a.y_m)*(c.x_m-b.x_m))
        denom = ab * bc * ac
        if denom > 1e-9:
            k = 2.0 * cross / denom
            rows.append((p.distance_m, k, 1.0/abs(k) if abs(k)>1e-9 else math.inf))
    return rows


def make_isolated_nurburgring_source(circuit_length_m, station_m):
    """Keep unrelated synthetic traffic clear of the two-car probe window.

    The shared fixture parks traffic at fixed absolute stations. Shifting the
    Nürburgring duel to a measured curve can place one of those fixture cars
    on top of C00/C01. Move only unrelated cars to separated stations.
    """
    base = make_source(circuit_length_m, station_m)
    rows = dict(base.samples_by_car)
    times = (0.0, 2.0, 4.0, 6.0, 8.0)
    for index, cid in enumerate(IDS[2:]):
        start = (station_m + 1500.0 + index * 110.0) % circuit_length_m
        rows[cid] = tuple(
            LateralMotionSampleV377(t, (start + sample_index * 5.0) % circuit_length_m,
                                    180.0, 0.0)
            for sample_index, t in enumerate(times)
        )
    return LateralMotionRunV377(circuit_length_m, rows)


class V405NurburgringTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.loaded = load_track_geometry_v394("Nürburgring", allow_unvalidated=True)
        cls.curves = curvature_rows(cls.loaded.geometry.points)

    def test_pinned_geometry_and_width_profile_are_finite(self):
        g = self.loaded.geometry
        self.assertGreater(len(g.points), 500)
        self.assertEqual(len(self.loaded.width_left_m_by_point), len(g.points))
        self.assertEqual(len(self.loaded.width_right_m_by_point), len(g.points))
        for values in (self.loaded.width_left_m_by_point,
                       self.loaded.width_right_m_by_point):
            self.assertTrue(all(math.isfinite(v) and v > 0 for v in values))
        print({
            "V405_NURBURGRING_GEOMETRY": {
                "points": len(g.points),
                "length_m": round(g.circuit_length_m, 3),
                "left_width_min_max_m": (round(min(self.loaded.width_left_m_by_point), 3),
                                         round(max(self.loaded.width_left_m_by_point), 3)),
                "right_width_min_max_m": (round(min(self.loaded.width_right_m_by_point), 3),
                                          round(max(self.loaded.width_right_m_by_point), 3)),
                "quality_status": self.loaded.quality_status,
            }
        })

    def test_signed_curvature_covers_both_turn_directions(self):
        signed = [k for _, k, _ in self.curves if abs(k) > 1e-5]
        self.assertTrue(signed)
        self.assertTrue(any(k > 0 for k in signed))
        self.assertTrue(any(k < 0 for k in signed))
        left = max(self.curves, key=lambda row: row[1])
        right = min(self.curves, key=lambda row: row[1])
        print({"V405_NURBURGRING_CURVATURE": {
            "samples": len(self.curves),
            "positive_peak_s_m": round(left[0], 2),
            "positive_peak_radius_m": round(left[2], 2),
            "negative_peak_s_m": round(right[0], 2),
            "negative_peak_radius_m": round(right[2], 2),
        }})

    def test_wide_clearance_probe_at_tight_turn_remains_fail_closed(self):
        station = max(self.curves, key=lambda row: row[1])[0]
        source = make_isolated_nurburgring_source(self.loaded.geometry.circuit_length_m, station)
        result = run_track_aware_overtake_v395(
            source, circuit_name="Nürburgring",
            scenario_id="inside_pass_wide_clearance",
            attacker_id="C00", defender_id="C01",
            max_lateral_speed_mps_by_car={cid: 3.0 for cid in IDS},
            max_lateral_accel_mps2_by_car={cid: 5.0 for cid in IDS},
            vehicle_length_m_by_car={cid: 4.5 for cid in IDS},
            vehicle_width_m_by_car={cid: 2.0 for cid in IDS},
            envelope_radius_m=0.75, initial_attacker_deficit_m=8.0,
            maximum_side_by_side_gap_m=4.1, required_exit_lead_m=4.0,
            # Synthetic QA-only wheel geometry; never promoted to car data.
            wheelbase_m_by_car={cid: 2.8 for cid in IDS},
            wheel_track_m_by_car={cid: 1.6 for cid in IDS},
            allow_unvalidated_geometry=True,
        )
        self.assertEqual(
            result.candidate_accepted,
            result.scenario_run.accepted
            and result.geometry_audit.overlap_count == 0
            and result.swept_geometry_audit.unresolved_interval_count == 0
            and result.track_limits_sampled_clear is not False,
        )
        acceptance = audit_continuous_duel_acceptance_v413(
            result.geometry_audit,
            vehicle_length_m_by_car={cid: 4.5 for cid in IDS},
            vehicle_width_m_by_car={cid: 2.0 for cid in IDS},
            sampled_candidate_accepted=result.candidate_accepted,
            max_subdivisions=4096,
        )
        self.assertTrue(acceptance.sampled_contact_free)
        self.assertTrue(acceptance.swept_fully_certified_clear)
        self.assertTrue(result.scenario_run.accepted)
        self.assertEqual(result.scenario_run.audit.envelope.overlaps, ())
        self.assertTrue(acceptance.accepted)
        print({"V405_NURBURGRING_WIDE_CLEARANCE_DIAGNOSTIC": {
            "station_m": round(station, 2),
            "sampled_overlaps": result.geometry_audit.overlap_count,
            "swept_clear": result.swept_geometry_audit.certified_clear_interval_count,
            "swept_unresolved": result.swept_geometry_audit.unresolved_interval_count,
            "track_limits_sampled_clear": result.track_limits_sampled_clear,
            "scenario_accepted": result.scenario_run.accepted,
            "longitudinal_passed": result.scenario_run.audit.longitudinal.passed,
            "side_by_side_gap_ok": result.scenario_run.audit.longitudinal.side_by_side_gap_ok,
            "exit_lead_ok": result.scenario_run.audit.longitudinal.exit_lead_ok,
            "envelope_clear": result.scenario_run.audit.envelope_clear,
            "envelope_overlaps": [{
                "time_s": row.timestamp_s,
                "car_a": row.car_a,
                "car_b": row.car_b,
                "centre_distance_m": round(row.centre_distance_m, 4),
                "required_clearance_m": round(row.required_clearance_m, 4),
            } for row in result.scenario_run.audit.envelope.overlaps[:12]],
            "candidate_accepted": result.candidate_accepted,
            "minimum_sampled_edge_margin_m": {
                "attacker": round(min(frame.attacker_track_edge_margin_m for frame in result.geometry_audit.frames
                                      if frame.attacker_track_edge_margin_m is not None), 6),
                "defender": round(min(frame.defender_track_edge_margin_m for frame in result.geometry_audit.frames
                                      if frame.defender_track_edge_margin_m is not None), 6),
            },
            "v413_gate_accepted": acceptance.accepted,
        }})

    def test_duel_probes_at_real_left_and_right_curve_stations(self):
        # The track stations come from measured signed curvature; vehicle
        # motion remains synthetic and is explicitly not race telemetry.
        left = max(self.curves, key=lambda row: row[1])[0]
        right = min(self.curves, key=lambda row: row[1])[0]
        results = []
        for label, station in (("positive_curvature", left), ("negative_curvature", right)):
            source = make_isolated_nurburgring_source(self.loaded.geometry.circuit_length_m, station)
            result = run_track_aware_overtake_v395(
                source, circuit_name="Nürburgring", scenario_id="inside_pass_clearance",
                attacker_id="C00", defender_id="C01",
                max_lateral_speed_mps_by_car={cid: 3.0 for cid in IDS},
                max_lateral_accel_mps2_by_car={cid: 5.0 for cid in IDS},
                vehicle_length_m_by_car={cid: 4.5 for cid in IDS},
                vehicle_width_m_by_car={cid: 2.0 for cid in IDS},
                envelope_radius_m=0.75, initial_attacker_deficit_m=8.0,
                maximum_side_by_side_gap_m=4.1, required_exit_lead_m=4.0,
                # Synthetic QA-only wheel geometry; never promoted to car data.
            wheelbase_m_by_car={cid: 2.8 for cid in IDS},
            wheel_track_m_by_car={cid: 1.6 for cid in IDS},
            allow_unvalidated_geometry=True,
            )
            swept = audit_swept_rectangles_v404(
                result.geometry_audit,
                vehicle_length_m_by_car={cid: 4.5 for cid in IDS},
                vehicle_width_m_by_car={cid: 2.0 for cid in IDS},
                max_subdivisions=4096,
            )
            results.append({
                "station_m": round(station, 2),
                "sampled_overlaps": result.geometry_audit.overlap_count,
                "scenario_accepted": result.scenario_run.accepted,
                "envelope_overlaps": len(result.scenario_run.audit.envelope.overlaps),
                "candidate_accepted_after_swept_gate": result.candidate_accepted,
                "track_limits_clear": result.track_limits_clear,
                "all_sampled_poses_within_track": all(
                    f.attacker_within_track and f.defender_within_track
                    for f in result.geometry_audit.frames),
                "swept_clear_intervals": swept.certified_clear_interval_count,
                "swept_unresolved_intervals": swept.unresolved_interval_count,
                "interval_diagnostics": [{
                    "index": row.interval_index,
                    "start_time_s": row.start_time_s,
                    "end_time_s": row.end_time_s,
                    "minimum_midpoint_sat_gap_m": round(row.minimum_midpoint_sat_gap_m, 6),
                    "motion_bound_m": round(row.motion_bound_m, 6),
                    "certified_clear": row.certified_clear,
                    "midpoint_overlap_detected": row.midpoint_overlap_detected,
                    "subdivisions": row.subdivisions,
                } for row in swept.intervals],
            })
        print({"V405_NURBURGRING_DUEL_PROBES_SYNTHETIC": results})
        self.assertEqual(len(results), 2)
        # Both probes are isolated from unrelated synthetic traffic; the
        # only rejection below is the continuous C00/C01 rectangle conflict.
        self.assertTrue(all(result["scenario_accepted"] for result in results))
        self.assertTrue(all(result["envelope_overlaps"] == 0 for result in results))
        # The first probe has an actual midpoint rectangle overlap hidden
        # between sampled poses; V395 must now reject it, not call it safe.
        self.assertTrue(results[0]["interval_diagnostics"][2]["midpoint_overlap_detected"])
        self.assertFalse(results[0]["candidate_accepted_after_swept_gate"])
        # The second probe has positive clearance in all four intervals.
        self.assertTrue(results[1]["candidate_accepted_after_swept_gate"])
        self.assertTrue(all(row["track_limits_clear"] is True for row in results))


    def test_six_additional_track_stations_keep_duel_gate_fail_closed(self):
        # Extend the two extreme-curvature probes to six distributed stations.
        # These remain synthetic motion tests; they check the geometry gate,
        # not real driver telemetry or production track approval.
        ordered = sorted(self.curves, key=lambda row: abs(row[1]))
        stations = [ordered[int((len(ordered) - 1) * fraction)][0]
                    for fraction in (0.05, 0.20, 0.40, 0.60, 0.80, 0.95)]
        diagnostics = []
        for station in stations:
            source = make_isolated_nurburgring_source(
                self.loaded.geometry.circuit_length_m, station
            )
            result = run_track_aware_overtake_v395(
                source, circuit_name="Nürburgring",
                scenario_id="inside_pass_clearance",
                attacker_id="C00", defender_id="C01",
                max_lateral_speed_mps_by_car={cid: 3.0 for cid in IDS},
                max_lateral_accel_mps2_by_car={cid: 5.0 for cid in IDS},
                vehicle_length_m_by_car={cid: 4.5 for cid in IDS},
                vehicle_width_m_by_car={cid: 2.0 for cid in IDS},
                envelope_radius_m=0.75, initial_attacker_deficit_m=8.0,
                maximum_side_by_side_gap_m=4.1, required_exit_lead_m=4.0,
                # Synthetic QA-only wheel geometry; never promoted to car data.
            wheelbase_m_by_car={cid: 2.8 for cid in IDS},
            wheel_track_m_by_car={cid: 1.6 for cid in IDS},
            allow_unvalidated_geometry=True,
            )
            diagnostics.append({
                "station_m": round(station, 2),
                "curvature_per_m": round(next(k for s, k, _ in self.curves
                                              if s == station), 6),
                "scenario_accepted": result.scenario_run.accepted,
                "envelope_overlaps": len(result.scenario_run.audit.envelope.overlaps),
                "sampled_rectangles_overlap": result.geometry_audit.overlap_count,
                "swept_clear_intervals": result.swept_geometry_audit.certified_clear_interval_count,
                "swept_unresolved_intervals": result.swept_geometry_audit.unresolved_interval_count,
                "track_limits_sampled_clear": result.track_limits_sampled_clear,
                "candidate_accepted": result.candidate_accepted,
                "interval_diagnostics": [{
                    "index": row.interval_index,
                    "start_time_s": row.start_time_s,
                    "end_time_s": row.end_time_s,
                    "minimum_midpoint_sat_gap_m": round(row.minimum_midpoint_sat_gap_m, 6),
                    "motion_bound_m": round(row.motion_bound_m, 6),
                    "certified_clear": row.certified_clear,
                    "midpoint_overlap_detected": row.midpoint_overlap_detected,
                    "subdivisions": row.subdivisions,
                } for row in result.swept_geometry_audit.intervals],
            })
            self.assertEqual(result.scenario_run.audit.envelope.overlaps, ())
            self.assertEqual(
                result.candidate_accepted,
                result.scenario_run.accepted
                and result.geometry_audit.overlap_count == 0
                and result.swept_geometry_audit.unresolved_interval_count == 0
                and result.track_limits_sampled_clear is not False,
            )
        print({"V405_NURBURGRING_SIX_STATION_SWEEP_SYNTHETIC": diagnostics})
        self.assertEqual(len(diagnostics), 6)


    def test_largest_width_steps_are_probed_at_duel_edge_margins(self):
        points = self.loaded.geometry.points
        right = self.loaded.width_right_m_by_point
        left = self.loaded.width_left_m_by_point
        ranked = sorted(
            range(len(points)),
            key=lambda i: max(
                abs(right[(i + 1) % len(points)] - right[i]),
                abs(left[(i + 1) % len(points)] - left[i]),
            ),
            reverse=True,
        )[:8]
        diagnostics = []
        for index in ranked:
            station = points[index].distance_m
            source = make_isolated_nurburgring_source(
                self.loaded.geometry.circuit_length_m, station
            )
            result = run_track_aware_overtake_v395(
                source, circuit_name="Nürburgring",
                scenario_id="inside_pass_wide_clearance",
                attacker_id="C00", defender_id="C01",
                max_lateral_speed_mps_by_car={cid: 3.0 for cid in IDS},
                max_lateral_accel_mps2_by_car={cid: 5.0 for cid in IDS},
                vehicle_length_m_by_car={cid: 4.5 for cid in IDS},
                vehicle_width_m_by_car={cid: 2.0 for cid in IDS},
                envelope_radius_m=0.75, initial_attacker_deficit_m=8.0,
                maximum_side_by_side_gap_m=4.1, required_exit_lead_m=4.0,
                # Synthetic QA-only wheel geometry; never promoted to car data.
            wheelbase_m_by_car={cid: 2.8 for cid in IDS},
            wheel_track_m_by_car={cid: 1.6 for cid in IDS},
            allow_unvalidated_geometry=True,
            )
            attacker_margins = [
                frame.attacker_track_edge_margin_m for frame in result.geometry_audit.frames
                if frame.attacker_track_edge_margin_m is not None
            ]
            defender_margins = [
                frame.defender_track_edge_margin_m for frame in result.geometry_audit.frames
                if frame.defender_track_edge_margin_m is not None
            ]
            diagnostics.append({
                "station_m": round(station, 3),
                "right_width_step_m": round(abs(right[(index + 1) % len(right)] - right[index]), 3),
                "left_width_step_m": round(abs(left[(index + 1) % len(left)] - left[index]), 3),
                "minimum_attacker_edge_margin_m": round(min(attacker_margins), 4),
                "minimum_defender_edge_margin_m": round(min(defender_margins), 4),
                "sampled_track_clear": result.track_limits_sampled_clear,
                "candidate_accepted": result.candidate_accepted,
                "swept_unresolved_intervals": result.swept_geometry_audit.unresolved_interval_count,
            })
        print({"V405_NURBURGRING_WIDTH_STEP_DUEL_PROBES": diagnostics})
        self.assertEqual(len(diagnostics), 8)
        self.assertTrue(all(row["minimum_attacker_edge_margin_m"] is not None for row in diagnostics))
        self.assertTrue(all(row["minimum_defender_edge_margin_m"] is not None for row in diagnostics))

    def test_tightest_station_wide_clearance_is_audited_not_assumed_safe(self):
        station = 4369.19
        source = make_isolated_nurburgring_source(self.loaded.geometry.circuit_length_m, station)
        result = run_track_aware_overtake_v395(
            source, circuit_name="Nürburgring", scenario_id="inside_pass_wide_clearance",
            attacker_id="C00", defender_id="C01",
            max_lateral_speed_mps_by_car={cid: 3.0 for cid in IDS},
            max_lateral_accel_mps2_by_car={cid: 5.0 for cid in IDS},
            vehicle_length_m_by_car={cid: 4.5 for cid in IDS},
            vehicle_width_m_by_car={cid: 2.0 for cid in IDS},
            envelope_radius_m=0.75, initial_attacker_deficit_m=8.0,
            maximum_side_by_side_gap_m=4.1, required_exit_lead_m=4.0,
            # Synthetic QA-only wheel geometry; never promoted to car data.
            wheelbase_m_by_car={cid: 2.8 for cid in IDS},
            wheel_track_m_by_car={cid: 1.6 for cid in IDS},
            allow_unvalidated_geometry=True,
        )
        self.assertEqual(
            result.candidate_accepted,
            result.scenario_run.accepted
            and result.geometry_audit.overlap_count == 0
            and result.swept_geometry_audit.unresolved_interval_count == 0
            and result.track_limits_sampled_clear is not False,
        )
        print({"V405_NURBURGRING_TIGHTEST_STATION_WIDE_CLEARANCE": {
            "station_m": station,
            "scenario_accepted": result.scenario_run.accepted,
            "envelope_overlaps": len(result.scenario_run.audit.envelope.overlaps),
            "sampled_rectangles_overlap": result.geometry_audit.overlap_count,
            "swept_clear_intervals": result.swept_geometry_audit.certified_clear_interval_count,
            "swept_unresolved_intervals": result.swept_geometry_audit.unresolved_interval_count,
            "track_limits_sampled_clear": result.track_limits_sampled_clear,
            "candidate_accepted": result.candidate_accepted,
            "interval_diagnostics": [{
                "index": row.interval_index,
                "minimum_midpoint_sat_gap_m": round(row.minimum_midpoint_sat_gap_m, 6),
                "motion_bound_m": round(row.motion_bound_m, 6),
                "certified_clear": row.certified_clear,
                "midpoint_overlap_detected": row.midpoint_overlap_detected,
            } for row in result.swept_geometry_audit.intervals],
        }})
    def test_nurburgring_source_sampling_and_width_integrity(self):
        points = self.loaded.geometry.points
        length = self.loaded.geometry.circuit_length_m
        stations = [point.distance_m for point in points]
        station_steps = [stations[i + 1] - stations[i] for i in range(len(stations) - 1)]
        station_steps.append(length - stations[-1])
        chord_lengths = [
            ((points[(i + 1) % len(points)].x_m - point.x_m) ** 2 +
             (points[(i + 1) % len(points)].y_m - point.y_m) ** 2) ** 0.5
            for i, point in enumerate(points)
        ]
        ratios = [chord / step for chord, step in zip(chord_lengths, station_steps)]
        right = self.loaded.width_right_m_by_point
        left = self.loaded.width_left_m_by_point
        self.assertEqual(len(points), len(right))
        self.assertEqual(len(points), len(left))
        self.assertTrue(all(width > 0.0 for width in right + left))
        self.assertTrue(all(0.0 < ratio <= 1.000001 for ratio in ratios))
        self.assertLess(max(abs(ratio - 1.0) for ratio in ratios), 1e-5)
        self.assertAlmostEqual(sum(station_steps), length, places=5)
        print({"V405_NURBURGRING_SOURCE_INTEGRITY": {
            "point_count": len(points),
            "circuit_length_m": length,
            "station_step_min_m": min(station_steps),
            "station_step_max_m": max(station_steps),
            "closure_chord_m": chord_lengths[-1],
            "closure_station_m": station_steps[-1],
            "max_chord_station_ratio_deviation": max(abs(ratio - 1.0) for ratio in ratios),
            "right_width_range_m": (min(right), max(right)),
            "left_width_range_m": (min(left), max(left)),
            "quality_status_remains": self.loaded.quality_status,
            "largest_adjacent_width_changes_m": sorted([
                (round(abs(right[(i + 1) % len(right)] - right[i]), 4),
                 round(abs(left[(i + 1) % len(left)] - left[i]), 4),
                 round(station_steps[i], 3), i)
                for i in range(len(points))
            ], reverse=True)[:8],
        }})

if __name__ == "__main__":
    unittest.main(verbosity=2)
