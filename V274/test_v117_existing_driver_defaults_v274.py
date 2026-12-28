import unittest

from V274.v117_existing_driver_defaults_v274 import (
    V91_DRIVER_DEFAULTS,
    apply_v91_existing_driver_defaults_v274,
)


class ExistingV91DriverDefaultsV274Tests(unittest.TestCase):
    def test_fills_only_missing_fields_using_existing_v91_values(self):
        payload = {"schema_version": 1, "drivers": [
            {"driver": "A", "crew_skill": 82},
            {"driver": "B", "pace_variation_s": 0.25},
            {"driver": "C"},
        ]}
        result = apply_v91_existing_driver_defaults_v274(payload)
        self.assertEqual(result["drivers"][0], {
            "driver": "A", "crew_skill": 82, "pace_variation_s": 0.0,
        })
        self.assertEqual(result["drivers"][1], {
            "driver": "B", "crew_skill": 70, "pace_variation_s": 0.25,
        })
        self.assertEqual(result["drivers"][2], {
            "driver": "C", "crew_skill": 70, "pace_variation_s": 0.0,
        })
        self.assertEqual(V91_DRIVER_DEFAULTS, {"crew_skill": 70, "pace_variation_s": 0.0})

    def test_does_not_mutate_input_payload(self):
        payload = {"schema_version": 1, "drivers": [{"driver": "A"}]}
        result = apply_v91_existing_driver_defaults_v274(payload)
        self.assertNotIn("crew_skill", payload["drivers"][0])
        self.assertNotIn("pace_variation_s", payload["drivers"][0])
        self.assertIsNot(result, payload)

    def test_preserves_invalid_explicit_values_for_v117_validation(self):
        payload = {"schema_version": 1, "drivers": [
            {"driver": "A", "crew_skill": "invalid", "pace_variation_s": -1},
        ]}
        result = apply_v91_existing_driver_defaults_v274(payload)
        self.assertEqual(result["drivers"][0]["crew_skill"], "invalid")
        self.assertEqual(result["drivers"][0]["pace_variation_s"], -1)

    def test_preserves_explicit_falsey_values_for_v117_validation(self):
        payload = {"schema_version": 1, "drivers": [
            {"driver": "A", "crew_skill": 0, "pace_variation_s": 0.0},
            {"driver": "B", "crew_skill": None, "pace_variation_s": False},
        ]}
        result = apply_v91_existing_driver_defaults_v274(payload)
        self.assertEqual(result["drivers"], payload["drivers"])
        self.assertIsNot(result["drivers"], payload["drivers"])

    def test_leaves_non_driver_or_malformed_payloads_unchanged(self):
        for payload in (None, [], {"schema_version": 1}, {"drivers": "invalid"}):
            self.assertIs(apply_v91_existing_driver_defaults_v274(payload), payload)


if __name__ == "__main__":
    unittest.main(verbosity=2)
