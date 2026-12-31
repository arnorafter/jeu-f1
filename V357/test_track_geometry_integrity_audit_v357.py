import json
import unittest
from pathlib import Path

from track_geometry_integrity_audit_v357 import audit_centerline_dataset_v357


ROOT = Path(__file__).resolve().parents[1]


class TrackGeometryIntegrityTestsV357(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.dataset = json.loads(
            (ROOT / "V141" / "tumftm_track_centerlines_v141.json")
            .read_text(encoding="utf-8")
        )

    def test_real_v141_dataset_has_twelve_valid_centerlines(self):
        report = audit_centerline_dataset_v357(self.dataset)
        self.assertEqual(report["declared_track_count"], 12)
        self.assertEqual(report["validated_track_count"], 12)
        self.assertEqual(report["source"], "TUMFTM/racetrack-database")
        self.assertTrue(all(track["polyline_length_m"] > 1000
                            for track in report["tracks"]))

    def test_every_source_track_has_unique_identity_and_points(self):
        report = audit_centerline_dataset_v357(self.dataset)
        names = [track["circuit"] for track in report["tracks"]]
        self.assertEqual(len(names), len(set(names)))
        self.assertEqual(len(names), 12)
        self.assertTrue(all(track["point_count"] >= 3
                            for track in report["tracks"]))

    def test_rejects_declared_track_count_mismatch(self):
        dataset = dict(self.dataset, track_count=13)
        with self.assertRaises(ValueError):
            audit_centerline_dataset_v357(dataset)

    def test_rejects_duplicate_circuit_names(self):
        dataset = dict(self.dataset)
        dataset["tracks"] = [dict(self.dataset["tracks"][0]),
                             dict(self.dataset["tracks"][0])]
        dataset["track_count"] = 2
        with self.assertRaises(ValueError):
            audit_centerline_dataset_v357(dataset)

    def test_rejects_non_finite_coordinates(self):
        dataset = json.loads(json.dumps(self.dataset))
        dataset["tracks"][0]["points"][0][0] = float("nan")
        with self.assertRaises(ValueError):
            audit_centerline_dataset_v357(dataset)

    def test_rejects_zero_length_segments(self):
        dataset = json.loads(json.dumps(self.dataset))
        dataset["tracks"][0]["points"][1] = dataset["tracks"][0]["points"][0]
        with self.assertRaises(ValueError):
            audit_centerline_dataset_v357(dataset)


if __name__ == "__main__":
    unittest.main()
