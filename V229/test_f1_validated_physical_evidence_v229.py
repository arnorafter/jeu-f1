"""Tests for V229 evidence-gated physical-data ingestion."""
import unittest

from V228.f1_vehicle_physical_characteristics_register_v228 import (
    ALL_PHYSICAL_FIELDS, build_vehicle_physical_register_v228,
)
from V229.f1_validated_physical_evidence_v229 import (
    UNITS, ingest_approved_physical_evidence_v229,
)


def row(car_id, field, value, **overrides):
    data = {
        "car_id": car_id, "field": field, "value": value, "unit": UNITS[field],
        "source_kind": "manufacturer_specification",
        "source_reference": "FIA technical document ID FIA-2026-001, section 3",
        "source_date": "2026-12-01", "approval_status": "approved",
    }
    data.update(overrides)
    return data


class ValidatedPhysicalEvidenceV229Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.register = build_vehicle_physical_register_v228()
        cls.car_id = cls.register["cars"][0]["car_id"]

    def test_empty_ingestion_preserves_all_missing_values(self):
        result = ingest_approved_physical_evidence_v229([])
        self.assertEqual(result["evidence_rows_accepted"], 0)
        self.assertEqual(result["motion_ready_car_count"], 0)
        self.assertEqual(result["force_ready_car_count"], 0)
        for car in result["cars"]:
            self.assertEqual(len(car["missing_physical_fields"]), len(ALL_PHYSICAL_FIELDS))

    def test_approved_value_is_added_with_provenance(self):
        result = ingest_approved_physical_evidence_v229([
            row(self.car_id, "max_accel_mps2", 12.5)
        ])
        car = next(c for c in result["cars"] if c["car_id"] == self.car_id)
        self.assertEqual(car["physical_characteristics"]["max_accel_mps2"], 12.5)
        self.assertEqual(car["evidence"]["max_accel_mps2"]["source_date"], "2026-12-01")
        self.assertEqual(car["motion_readiness"], "NOT_READY")

    def test_rejects_unapproved_or_untraceable_values(self):
        for overrides in (
            {"approval_status": "pending"},
            {"source_reference": ""},
            {"source_kind": "synthetic_test_fixture"},
            {"unit": "seconds"},
        ):
            with self.subTest(overrides=overrides):
                with self.assertRaises(ValueError):
                    evidence = row(self.car_id, "max_speed_kmh", 340)
                    evidence.update(overrides)
                    ingest_approved_physical_evidence_v229([evidence])

    def test_rejects_placeholder_references_and_invalid_calendar_dates(self):
        for overrides in (
            {"source_reference": "TBD"},
            {"source_reference": "https://example.invalid/technical-document"},
            {"source_date": "2026-02-30"},
            {"source_date": "2026-1-01"},
        ):
            with self.subTest(overrides=overrides):
                with self.assertRaises(ValueError):
                    evidence = row(self.car_id, "max_speed_kmh", 340)
                    evidence.update(overrides)
                    ingest_approved_physical_evidence_v229([evidence])

    def test_rejects_non_scalar_identity_and_source_metadata(self):
        for overrides in (
            {"car_id": ["not", "scalar"]},
            {"field": ["max_speed_kmh"]},
            {"source_kind": ["manufacturer_specification"]},
        ):
            with self.subTest(overrides=overrides):
                evidence = row(self.car_id, "max_speed_kmh", 340)
                evidence.update(overrides)
                with self.assertRaises(ValueError):
                    ingest_approved_physical_evidence_v229([evidence])

    def test_rejects_non_http_url_reference(self):
        with self.assertRaises(ValueError):
            ingest_approved_physical_evidence_v229([
                row(self.car_id, "max_speed_kmh", 340,
                    source_reference="file:///tmp/technical-document")
            ])

    def test_rejects_bool_nan_out_of_range_and_unknown_car(self):
        for value in (True, float("nan"), 999):
            with self.subTest(value=value):
                with self.assertRaises(ValueError):
                    ingest_approved_physical_evidence_v229([
                        row(self.car_id, "max_speed_kmh", value)
                    ])
        with self.assertRaises(ValueError):
            ingest_approved_physical_evidence_v229([
                row("unknown-driver", "max_speed_kmh", 340)
            ])

    def test_rejects_duplicate_and_overwrite(self):
        evidence = row(self.car_id, "max_speed_kmh", 340)
        with self.assertRaises(ValueError):
            ingest_approved_physical_evidence_v229([evidence, evidence])
        seeded = build_vehicle_physical_register_v228()
        seeded["cars"][0]["physical_characteristics"]["max_speed_kmh"] = 330
        with self.assertRaises(ValueError):
            ingest_approved_physical_evidence_v229([evidence], seeded)

    def test_does_not_mutate_input_register(self):
        original = build_vehicle_physical_register_v228()
        ingest_approved_physical_evidence_v229([
            row(self.car_id, "max_speed_kmh", 340)
        ], original)
        self.assertIsNone(original["cars"][0]["physical_characteristics"]["max_speed_kmh"])


if __name__ == "__main__":
    unittest.main()
