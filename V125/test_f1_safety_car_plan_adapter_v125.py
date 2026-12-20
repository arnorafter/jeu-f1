import unittest

from f1_safety_car_plan_adapter_v125 import load_safety_car_candidates_v125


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


class V125SafetyCarPlanAdapterTests(unittest.TestCase):
    def test_candidate_maps_to_inclusive_v99_laps_and_next_lap_restart(self):
        candidate, = load_safety_car_candidates_v125(fixture())
        interval = candidate.to_v99_interval()
        self.assertEqual((interval.start_lap, interval.end_lap), (25, 29))
        self.assertEqual(candidate.restart_lap, 30)

    def test_v98_plan_requires_explicit_queue_and_release_decision(self):
        candidate, = load_safety_car_candidates_v125(fixture())
        plan = candidate.to_v98_plan(queue_lap=27, release_lapped_cars=False)
        self.assertEqual(
            (plan.deploy_lap, plan.queue_lap, plan.call_in_lap, plan.restart_lap),
            (25, 27, 29, 30),
        )
        self.assertFalse(plan.release_lapped_cars)

    def test_v117_payload_is_complete_and_preserves_explicit_choice(self):
        candidate, = load_safety_car_candidates_v125(fixture())
        payload = candidate.to_v117_payload(
            queue_lap=27, release_lapped_cars=True
        )
        self.assertEqual(payload, {
            "deploy_lap": 25,
            "queue_lap": 27,
            "release_lapped_cars": True,
            "call_in_lap": 29,
            "restart_lap": 30,
        })

    def test_invalid_queue_lap_is_rejected(self):
        candidate, = load_safety_car_candidates_v125(fixture())
        with self.assertRaises(ValueError):
            candidate.to_v98_plan(queue_lap=25, release_lapped_cars=False)

    def test_missing_release_decision_is_rejected(self):
        candidate, = load_safety_car_candidates_v125(fixture())
        with self.assertRaises(ValueError):
            candidate.to_v98_plan(queue_lap=27, release_lapped_cars=None)

    def test_incomplete_or_last_lap_window_is_not_promoted(self):
        data = fixture()
        data["grand_prix"][0]["sessions"][0]["safety_car_windows"].append({
            "start_lap": 68,
            "end_lap": 70,
            "incident_id": "end-of-race",
        })
        self.assertEqual(len(load_safety_car_candidates_v125(data)), 1)

    def test_wrong_schema_is_rejected(self):
        with self.assertRaises(ValueError):
            load_safety_car_candidates_v125({"schema": "other"})


if __name__ == "__main__":
    unittest.main(verbosity=2)
