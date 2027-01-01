import unittest

from V455.vehicle_dimension_evidence_contract_v455 import (
    DIMENSION_FIELDS, DimensionEvidenceV455,
    empty_vehicle_dimension_intake_v455, validate_vehicle_dimensions_v455,\n    build_official_vehicle_dimension_intake_v455,
)


class VehicleDimensionEvidenceContractTests(unittest.TestCase):
    def evidence(self, car="CAR-01"):
        return {
            field: DimensionEvidenceV455(
                source_name="Car technical specification",
                source_url="https://example.org/specification",
                source_date="2024-01-01",
                checked_on="2027-01-01",
                unit="m",
                car_scope=car,
                reviewer="independent-reviewer",
            )
            for field in DIMENSION_FIELDS
        }

    def values(self):
        return {
            "vehicle_length_m": 5.0,
            "vehicle_width_m": 2.0,
            "wheelbase_m": 3.5,
            "axle_track_width_m": 1.6,
        }

    def test_blank_18_car_intake_has_no_invented_dimensions(self):
        result = empty_vehicle_dimension_intake_v455([f"CAR-{i:02d}" for i in range(18)])
        self.assertEqual(len(result["cars"]), 18)
        for car in result["cars"].values():
            self.assertTrue(all(v is None for v in car["dimensions_m"].values()))
            self.assertFalse(car["accepted_for_runtime"])

    def test_official_intake_uses_the_18_v228_cars(self):
        result = build_official_vehicle_dimension_intake_v455()
        self.assertEqual(result["source_register"], "V228")
        self.assertEqual(result["source_register_car_count"], 18)
        self.assertEqual(len(result["cars"]), 18)
        self.assertTrue(all(
            all(value is None for value in car["dimensions_m"].values())
            for car in result["cars"].values()
        ))

    def test_requires_exactly_four_dimensions(self):
        with self.assertRaisesRegex(ValueError, "exactly the four"):
            validate_vehicle_dimensions_v455("CAR-01", {"wheelbase_m": 3.5}, {})

    def test_rejects_missing_or_wrong_scope_evidence(self):
        evidence = self.evidence("OTHER-CAR")
        with self.assertRaisesRegex(ValueError, "identify this car"):
            validate_vehicle_dimensions_v455("CAR-01", self.values(), evidence)

    def test_rejects_non_positive_or_non_finite_dimensions(self):
        values = self.values()
        values["wheelbase_m"] = 0
        with self.assertRaisesRegex(ValueError, "finite and positive"):
            validate_vehicle_dimensions_v455("CAR-01", values, self.evidence())

    def test_rejects_non_metric_evidence(self):
        evidence = self.evidence()
        evidence["vehicle_width_m"] = DimensionEvidenceV455(
            "Spec", "https://example.org/spec", "2024-01-01", "2027-01-01",
            "cm", "CAR-01", "reviewer"
        )
        with self.assertRaisesRegex(ValueError, "SI metres"):
            validate_vehicle_dimensions_v455("CAR-01", self.values(), evidence)

    def test_complete_intake_still_requires_human_promotion(self):
        result = validate_vehicle_dimensions_v455("CAR-01", self.values(), self.evidence())
        self.assertEqual(result["status"], "SOURCE_REVIEW_REQUIRED")
        self.assertFalse(result["accepted_for_runtime"])


if __name__ == "__main__":
    unittest.main()
