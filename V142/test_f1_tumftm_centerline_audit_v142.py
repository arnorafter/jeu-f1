import json
import tempfile
import unittest
from pathlib import Path

from V142.f1_tumftm_centerline_audit_v142 import audit_tumftm_centerlines_v142


class V142CenterlineAuditTests(unittest.TestCase):
    def test_imported_dataset_has_twelve_structurally_valid_closed_tracks(self):
        report = audit_tumftm_centerlines_v142()
        self.assertEqual(report["audit_version"], "V142")
        self.assertEqual(report["track_count"], 12)
        self.assertEqual(report["total_centerline_points"], 11935)
        self.assertTrue(report["all_closed_segments_valid"])
        self.assertTrue(all(row["zero_length_segments"] == 0 for row in report["tracks"]))
        self.assertEqual(report["source"], "TUMFTM/racetrack-database")
        self.assertEqual(report["license"], "LGPL-3.0")

    def test_cota_and_monza_have_high_resolution_centerlines(self):
        report = audit_tumftm_centerlines_v142()
        rows = {row["circuit"]: row for row in report["tracks"]}
        self.assertEqual(rows["États-Unis (COTA)"]["point_count"], 1102)
        self.assertAlmostEqual(rows["États-Unis (COTA)"]["closed_length_m"], 5507.5, places=1)
        self.assertEqual(rows["Monza"]["point_count"], 1159)

    def test_rejects_duplicate_circuit_names(self):
        data = {"tracks": [
            {"circuit": "A", "point_count": 3, "points": [[0, 0], [1, 0], [0, 1]]},
            {"circuit": "A", "point_count": 3, "points": [[0, 0], [1, 0], [0, 1]]},
        ]}
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "tracks.json"
            path.write_text(json.dumps(data), encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "unique"):
                audit_tumftm_centerlines_v142(path)

    def test_rejects_non_finite_coordinates_and_zero_length_segments(self):
        for points, expected in (
            ([[0, 0], [1, 0], [float("inf"), 1]], "finite"),
            ([[0, 0], [1, 0], [0, 0]], "degenerate"),
        ):
            data = {"tracks": [{"circuit": "A", "point_count": 3, "points": points}]}
            with tempfile.TemporaryDirectory() as directory:
                path = Path(directory) / "tracks.json"
                path.write_text(json.dumps(data), encoding="utf-8")
                with self.assertRaisesRegex(ValueError, expected):
                    audit_tumftm_centerlines_v142(path)

    def test_rejects_declared_point_count_mismatch(self):
        data = {"tracks": [{"circuit": "A", "point_count": 4, "points": [[0, 0], [1, 0], [0, 1]]}]}
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "tracks.json"
            path.write_text(json.dumps(data), encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "point_count"):
                audit_tumftm_centerlines_v142(path)


if __name__ == "__main__":
    unittest.main()
