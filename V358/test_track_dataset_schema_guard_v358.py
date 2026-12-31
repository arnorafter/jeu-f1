import json
import unittest
from pathlib import Path

from track_dataset_schema_guard_v358 import audit_track_dataset_schema_v358


ROOT = Path(__file__).resolve().parents[1]


class TrackDatasetSchemaGuardTestsV358(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.dataset = json.loads(
            (ROOT / "V141" / "tumftm_track_centerlines_v141.json")
            .read_text(encoding="utf-8")
        )

    def test_real_v141_source_passes_schema_and_geometry_guards(self):
        report = audit_track_dataset_schema_v358(self.dataset)
        self.assertEqual(report["validated_track_count"], 12)
        self.assertEqual(
            report["geometry_audit"]["audit"],
            "V357_TRACK_GEOMETRY_SOURCE_INTEGRITY",
        )

    def test_rejects_non_object_dataset_root(self):
        for invalid in (None, [], "tracks", 12):
            with self.subTest(invalid=invalid):
                with self.assertRaises(ValueError):
                    audit_track_dataset_schema_v358(invalid)

    def test_rejects_non_object_track_record(self):
        dataset = dict(self.dataset)
        dataset["tracks"] = [None]
        dataset["track_count"] = 1
        with self.assertRaisesRegex(ValueError, "JSON object"):
            audit_track_dataset_schema_v358(dataset)

    def test_rejects_non_string_circuit_identity(self):
        dataset = json.loads(json.dumps(self.dataset))
        dataset["tracks"][0]["circuit"] = 42
        with self.assertRaisesRegex(ValueError, "string circuit identity"):
            audit_track_dataset_schema_v358(dataset)

    def test_rejects_non_list_points_container(self):
        dataset = json.loads(json.dumps(self.dataset))
        dataset["tracks"][0]["points"] = {}
        with self.assertRaisesRegex(ValueError, "points list"):
            audit_track_dataset_schema_v358(dataset)


if __name__ == "__main__":
    unittest.main()
