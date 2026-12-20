import unittest

from f1_safety_car_plan_adapter_v125 import load_historical_safety_car_samples_v125


def fixture():
    return {
        "schema": "jeu-f1-safety-car-reference-v124",
        "grand_prix": [{
            "gp": "Canada",
            "sessions": [{
                "session_key": "9531",
                "race_laps": 70,
                "safety_car_windows": [{
                    "start_lap": 25,
                    "end_lap": 29,
                    "incident_id": "openf1-9531-sc-1",
                }],
            }],
        }],
    }


class V125HistoricalSafetyCarSamplesTests(unittest.TestCase):
    def test_loads_historical_window_as_read_only_sample(self):
        sample, = load_historical_safety_car_samples_v125(fixture())
        self.assertEqual(
            (sample.deploy_lap, sample.call_in_lap, sample.duration_laps),
            (25, 29, 5),
        )
        self.assertEqual(sample.gp, "Canada")
        self.assertFalse(hasattr(sample, "to_v98_plan"))
        self.assertFalse(hasattr(sample, "to_v117_payload"))

    def test_invalid_or_incomplete_windows_are_not_promoted(self):
        data = fixture()
        data["grand_prix"][0]["sessions"][0]["safety_car_windows"].extend([
            {"start_lap": 68, "end_lap": 70, "incident_id": "last-lap"},
            {"start_lap": 4, "end_lap": 3, "incident_id": "invalid"},
        ])
        samples = load_historical_safety_car_samples_v125(data)
        self.assertEqual(len(samples), 2)
        # Even valid historical samples remain data-only and have no plan factory.
        self.assertTrue(all(not hasattr(x, "to_v98_plan") for x in samples))

    def test_wrong_schema_is_rejected(self):
        with self.assertRaises(ValueError):
            load_historical_safety_car_samples_v125({"schema": "other"})


if __name__ == "__main__":
    unittest.main(verbosity=2)
