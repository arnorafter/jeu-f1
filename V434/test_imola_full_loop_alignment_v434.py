"""V434 — full-loop Imola WGS84 shape comparison, reproducible from pinned snapshots."""
import json
import math
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ATLAS = ROOT / "V434" / "imola_atlas_centerline_v434.geojson"
V361 = ROOT / "V434" / "imola_v361_reference_centerline_v434.geojson"
REPORT = ROOT / "V434" / "imola_full_loop_alignment_v434.json"

def project(point):
    lon, lat = point
    radius = 6_371_000.0
    lat0 = math.radians(44.34)
    return ((lon - 11.71) * math.cos(lat0) * radius * math.pi / 180,
            (lat - 44.34) * radius * math.pi / 180)

def point_segment_distance(p, a, b):
    dx, dy = b[0] - a[0], b[1] - a[1]
    denom = dx * dx + dy * dy
    u = 0.0 if denom == 0 else ((p[0] - a[0]) * dx + (p[1] - a[1]) * dy) / denom
    u = max(0.0, min(1.0, u))
    return math.hypot(p[0] - a[0] - u * dx, p[1] - a[1] - u * dy)

def directed_residuals(source, target):
    return [min(point_segment_distance(p, target[i], target[i + 1])
                for i in range(len(target) - 1))
            for p in source[:-1]]

def polyline_length(points):
    return sum(math.dist(a, b) for a, b in zip(points, points[1:]))

class V434ImolaFullLoopAlignmentTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        atlas_doc = json.loads(ATLAS.read_text(encoding="utf-8"))
        cls.atlas = next(f["geometry"]["coordinates"] for f in atlas_doc["features"]
                         if f["properties"].get("role") == "outline")
        cls.v361 = json.loads(V361.read_text(encoding="utf-8"))["features"][0]["geometry"]["coordinates"]
        cls.report = json.loads(REPORT.read_text(encoding="utf-8"))
        cls.a = [project(p) for p in cls.atlas]
        cls.v = [project(p) for p in cls.v361]

    def test_full_lap_snapshots_are_closed_and_have_expected_density(self):
        self.assertEqual(len(self.atlas), 325)
        self.assertEqual(len(self.v361), 84)
        self.assertEqual(self.atlas[0], self.atlas[-1])
        self.assertEqual(self.v361[0], self.v361[-1])

    def test_full_loop_directed_residuals_match_recorded_statistics(self):
        a_to_v = directed_residuals(self.a, self.v)
        v_to_a = directed_residuals(self.v, self.a)
        self.assertEqual(len(a_to_v), 324)
        self.assertEqual(len(v_to_a), 83)
        self.assertAlmostEqual(sum(a_to_v) / len(a_to_v), 1.893, delta=0.01)
        self.assertAlmostEqual(math.sqrt(sum(x*x for x in a_to_v) / len(a_to_v)), 2.289, delta=0.01)
        self.assertAlmostEqual(max(a_to_v), 5.287, delta=0.02)
        self.assertAlmostEqual(sum(v_to_a) / len(v_to_a), 1.913, delta=0.01)
        self.assertAlmostEqual(math.sqrt(sum(x*x for x in v_to_a) / len(v_to_a)), 2.271, delta=0.01)
        self.assertAlmostEqual(max(v_to_a), 5.014, delta=0.02)
        self.assertGreaterEqual(sum(x < 10 for x in a_to_v), 324)
        self.assertGreaterEqual(sum(x < 10 for x in v_to_a), 83)

    def test_atlas_corner_markers_are_preserved_but_not_called_fia_stationing(self):
        markers = self.report["corner_markers"]
        self.assertEqual(len(markers), 19)
        self.assertEqual([x["number"] for x in markers], list(range(1, 20)))
        self.assertTrue(all(0 <= x["marker"] <= 1 for x in markers))
        self.assertEqual(self.report["corner_markers_source"]["known_limit"].split(";")[0],
                         "README says 8 of 19 corners named")

    def test_length_metrics_and_report_scope(self):
        self.assertAlmostEqual(polyline_length(self.a), 4904.629, delta=0.02)
        self.assertAlmostEqual(polyline_length(self.v), 4898.212, delta=0.02)
        self.assertAlmostEqual(self.report["metrics"]["length_difference_m"], 6.417, delta=0.01)
        limits = " ".join(self.report["limits"]).lower()
        self.assertIn("no left/right track-edge profile", limits)
        self.assertIn("not yet reconciled with fia", limits)
        self.assertIn("no lateral room", limits)

if __name__ == "__main__":
    unittest.main(verbosity=2)
