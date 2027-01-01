import unittest

from V463.live_replay_scene_v463 import build_replay_scene_v463


class LiveReplaySceneV463Tests(unittest.TestCase):
    def test_confirmed_overtake_scene(self):
        scene = build_replay_scene_v463({"kind": "OVERTAKE_CONFIRMED", "facts": {"lap": 3}})
        self.assertEqual(scene["scene"], "OVERTAKE")
        self.assertFalse(scene["sporting_outcome_inferred"])

    def test_defence_scene(self):
        scene = build_replay_scene_v463({"kind": "DEFENCE_CONFIRMED", "facts": {
            "attacker_id": "CAR-02", "defender_id": "CAR-01", "lap": 4,
        }})
        self.assertEqual(scene["scene"], "DEFENCE")
        self.assertEqual(scene["defender_id"], "CAR-01")

    def test_contact_scene_requires_explicit_collision_incident(self):
        scene = build_replay_scene_v463({"kind": "INCIDENT", "facts": {"kind": "COLLISION"}})
        self.assertEqual(scene["scene"], "CONTACT")
        self.assertEqual(scene["result"], "CONTACT_RECORDED")
        self.assertFalse(scene["collision_invented"])

    def test_non_collision_incident_is_not_contact(self):
        scene = build_replay_scene_v463({"kind": "INCIDENT", "facts": {"kind": "SPIN"}})
        self.assertEqual(scene["scene"], "INCIDENT")

    def test_unknown_event_has_no_scene(self):
        self.assertIsNone(build_replay_scene_v463({"kind": "PIT_STOP", "facts": {}}))

    def test_malformed_facts_rejected(self):
        with self.assertRaises(ValueError):
            build_replay_scene_v463({"kind": "INCIDENT", "facts": []})


if __name__ == "__main__":
    unittest.main()
