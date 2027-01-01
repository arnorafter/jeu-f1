"""V432 — Abu Dhabi current-layout OSM centreline and duel-side QA.

The OSM centreline is a current 2021+ GP-layout source. It corroborates V406
shape but does not contain local track edges or widths. Synthetic probes may
validate centreline-based inside/outside classification only.
"""
import json
import math
import unittest
from pathlib import Path

from V393.track_frame_duel_geometry_v393 import (
    TrackCentrelinePointV393, TrackGeometryV393, _turn_sign_v393,
    audit_track_frame_duel_v393,
)
from V413.continuous_duel_acceptance_v413 import audit_continuous_duel_acceptance_v413
from V415.test_three_circuit_duel_probes_v415 import (
    IDS, curvature_rows, make_probe_run,
)
from V429.stable_duel_side_v429 import audit_stable_duel_side_v429

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "V432" / "abu_dhabi_osm_centerline_v432.json"
V406 = ROOT / "V406" / "three_missing_circuit_source_recovery_v406.json"
RADIUS_M = 6371008.8
LAT0 = 24.47
LON0 = 54.605
OFFSETS_M = (6.0, 10.0, 20.0, 30.0, 36.0)


def project_lon_lat(point):
    lon, lat = point
    lat0 = math.radians(LAT0)
    return (
        (lon - LON0) * math.pi / 180.0 * RADIUS_M * math.cos(lat0),
        (lat - LAT0) * math.pi / 180.0 * RADIUS_M,
    )


def polyline_length(points):
    return sum(math.hypot(b[0] - a[0], b[1] - a[1])
               for a, b in zip(points, points[1:]))


def resample_closed(points, count):
    cumulative = [0.0]
    for a, b in zip(points, points[1:]):
        cumulative.append(cumulative[-1] + math.hypot(b[0] - a[0], b[1] - a[1]))
    total = cumulative[-1]
    result = []
    segment = 1
    for index in range(count):
        distance = total * index / count
        while segment < len(cumulative) - 1 and cumulative[segment] < distance:
            segment += 1
        span = cumulative[segment] - cumulative[segment - 1]
        ratio = (distance - cumulative[segment - 1]) / span
        a, b = points[segment - 1], points[segment]
        result.append((a[0] + ratio * (b[0] - a[0]),
                       a[1] + ratio * (b[1] - a[1])))
    return result


def similarity_fit(source, target):
    n = len(source)
    mx = sum(p[0] for p in source) / n
    my = sum(p[1] for p in source) / n
    nx = sum(p[0] for p in target) / n
    ny = sum(p[1] for p in target) / n
    dot = cross = denominator = 0.0
    for p, q in zip(source, target):
        px, py = p[0] - mx, p[1] - my
        qx, qy = q[0] - nx, q[1] - ny
        dot += px * qx + py * qy
        cross += px * qy - py * qx
        denominator += px * px + py * py
    angle = math.atan2(cross, dot)
    scale = math.hypot(dot, cross) / denominator
    cosine, sine = math.cos(angle), math.sin(angle)
    error = 0.0
    for p, q in zip(source, target):
        x, y = p[0] - mx, p[1] - my
        xx = scale * (cosine * x - sine * y) + nx
        yy = scale * (sine * x + cosine * y) + ny
        error += (xx - q[0]) ** 2 + (yy - q[1]) ** 2
    return math.sqrt(error / n), scale, math.degrees(angle)


def best_cyclic_fit(source, target):
    n = len(source)
    best = None
    for reverse in (False, True):
        for shift in range(n):
            candidate = tuple(target[(shift + (-i if reverse else i)) % n]
                              for i in range(n))
            rms, scale, angle = similarity_fit(source, candidate)
            if best is None or rms < best["rms_m"]:
                best = {"rms_m": rms, "scale": scale,
                        "rotation_deg": angle, "shift": shift,
                        "reversed": reverse}
    return best


def track_from_osm(points_lon_lat, spacing_m=10.0):
    projected = [project_lon_lat(p) for p in points_lon_lat]
    cumulative = [0.0]
    for a, b in zip(projected, projected[1:]):
        cumulative.append(cumulative[-1] + math.hypot(b[0] - a[0], b[1] - a[1]))
    length = cumulative[-1]
    # Resample the existing centreline at uniform 10 m stations. This changes
    # only sampling density; it does not add any track-edge or width assumption.
    rows = []
    segment = 1
    distance = 0.0
    while distance < length:
        while segment < len(cumulative) - 1 and cumulative[segment] < distance:
            segment += 1
        span = cumulative[segment] - cumulative[segment - 1]
        ratio = (distance - cumulative[segment - 1]) / span
        a, b = projected[segment - 1], projected[segment]
        x = a[0] + ratio * (b[0] - a[0])
        y = a[1] + ratio * (b[1] - a[1])
        rows.append(TrackCentrelinePointV393(distance, x, y))
        distance += spacing_m
    return TrackGeometryV393(length, tuple(rows))


def select_stable_windows(track):
    candidates = []
    for station, signed in curvature_rows(track):
        signs = tuple(_turn_sign_v393(track, station + offset) for offset in OFFSETS_M)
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
    return selected


class V432AbuDhabiOSMCentrelineTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = json.loads(DATA.read_text(encoding="utf-8"))
        cls.v406 = json.loads(V406.read_text(encoding="utf-8"))
        cls.row = next(x for x in cls.v406["tracks"] if x["official_gp"] == "Abu Dhabi")
        cls.points = cls.data["source"]["coordinates_lon_lat"]

    def test_current_layout_source_identity_and_closed_centreline(self):
        src = self.data["source"]
        self.assertEqual(src["osm_relation_id"], 11378665)
        self.assertEqual(src["repository_commit"],
                         "2d396b7b67c3195f4bf2c663615e3b134e0d651a")
        self.assertEqual(src["license"], "ODbL 1.0")
        self.assertEqual(src["geometry_role"], "centerline")
        self.assertEqual(len(self.points), 351)
        self.assertEqual(self.points[0], self.points[-1])
        self.assertEqual(self.data["official_reference"]["length_m"], 5281)
        self.assertEqual(self.data["official_reference"]["turn_count"], 16)

    def test_osm_and_v406_lengths_and_shape_are_consistent(self):
        osm_xy = [project_lon_lat(p) for p in self.points]
        v406_xy = [project_lon_lat(p) for p in self.row["coordinates_lon_lat"]]
        osm_length = polyline_length(osm_xy)
        v406_length = polyline_length(v406_xy)
        self.assertAlmostEqual(osm_length, 5296.9147, delta=0.1)
        self.assertAlmostEqual(v406_length, 5292.7441, delta=0.1)
        self.assertLess(abs(osm_length - 5281) / 5281, 0.005)
        self.assertLess(abs(v406_length - 5281) / 5281, 0.005)
        fit = best_cyclic_fit(resample_closed(osm_xy, 400),
                              resample_closed(v406_xy, 400))
        self.assertLess(fit["rms_m"], 4.0)
        self.assertGreater(fit["scale"], 0.995)
        self.assertLess(fit["scale"], 1.005)
        self.assertFalse(fit["reversed"])
        self.assertAlmostEqual(fit["rms_m"], 3.04384, delta=0.05)

    def test_turn_markers_are_supplementary_not_official_stationing(self):
        corners = self.data["corner_metadata"]["markers"]
        self.assertEqual(len(corners), 16)
        markers = [row["marker"] for row in corners]
        self.assertEqual(markers, sorted(markers))
        self.assertEqual(self.data["corner_metadata"]["source_note"][:10], "Track Atla")
        self.assertIn("0/16", self.data["corner_metadata"]["source_note"])

    def test_widths_remain_unknown_and_no_global_width_is_imported(self):
        widths = self.data["width_profile"]
        self.assertEqual(widths["status"],
                         "UNKNOWN_NO_STATION_BY_STATION_LEFT_RIGHT_WIDTHS")
        self.assertEqual(widths["elements_with_explicit_width_tags"], 0)
        self.assertFalse(widths["edge_geometry_present"])
        self.assertIsNone(widths["permitted_reference_width_m"])

    def test_two_separated_windows_have_stable_inside_outside_duels(self):
        track = track_from_osm(self.points, spacing_m=10.0)
        selected = select_stable_windows(track)
        self.assertEqual(len(selected), 2,
                         "Current OSM centreline must provide two separated stable windows")
        self.assertAlmostEqual(selected[0][0], 2730.0, delta=25.0)
        self.assertAlmostEqual(selected[1][0], 5150.0, delta=25.0)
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
                stable = audit_stable_duel_side_v429(audit)
                side_frames = [f for f in audit.frames if f.longitudinal_overlap]
                expected_inside = "C00" if side == "inside" else "C01"
                self.assertTrue(side_frames)
                self.assertEqual(audit.overlap_count, 0)
                self.assertTrue(gate.accepted)
                self.assertEqual(gate.swept_audit.unresolved_interval_count, 0)
                self.assertTrue(stable.accepted, stable.reason)
                self.assertEqual(stable.inside_car_id, expected_inside)
                self.assertTrue(all(f.inside_car_id == expected_inside for f in side_frames))
                self.assertTrue(all(f.attacker_track_edge_margin_m is None
                                    and f.defender_track_edge_margin_m is None
                                    for f in audit.frames))
                results.append({
                    "window": window_index, "station_m": round(station, 1),
                    "signed_curvature": round(signed, 8), "side": side,
                    "overlap_count": audit.overlap_count,
                    "swept_unresolved": gate.swept_audit.unresolved_interval_count,
                    "stable_inside_car": stable.inside_car_id,
                    "edge_margins": "UNKNOWN",
                })
        print({"V432_ABU_DHABI_OSM_DUEL_SIDE_QA": results})
        self.assertEqual(len(results), 4)


if __name__ == "__main__":
    unittest.main(verbosity=2)
