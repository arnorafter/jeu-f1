import os, sys, unittest
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(__file__)))
V116_SRC = os.path.join(ROOT, "releases", "v116", "src")
V117_SRC = os.path.join(ROOT, "releases", "v117", "src")
sys.path.insert(0, V117_SRC)
sys.path.insert(0, V116_SRC)
from f1_official_driver_roster_v53 import load_official_roster_v53
from f1_practice_weekend_v116 import build_practice_handoff_v116
from f1_qualifying_pace_v117 import build_qualifying_pace_v117, run_grand_prix_weekend_v117

class V117QualifyingPaceTests(unittest.TestCase):
    def setUp(self):
        self.roster = os.path.join(V116_SRC, "V53_official_driver_roster.csv")
        self.profiles = load_official_roster_v53(self.roster)
        self.sessions = [
            {"session": 1, "program": "aerodynamics", "tests": [
                {"parameter": "front_wing", "engineer_range": [60, 80]},
                {"parameter": "rear_wing", "engineer_range": [55, 75]},
                {"parameter": "ride_height", "engineer_range": [62, 82]}]},
            {"session": 2, "program": "mechanical_grip", "tests": [
                {"parameter": "suspension", "engineer_range": [60, 78]},
                {"parameter": "ride_height", "engineer_range": [68, 76]},
                {"parameter": "differential", "engineer_range": [58, 74]}]},
            {"session": 3, "program": "braking", "tests": [
                {"parameter": "brake_balance", "engineer_range": [64, 84]},
                {"parameter": "suspension", "engineer_range": [66, 72]},
                {"parameter": "differential", "engineer_range": [65, 70]}]},
        ]
        self.feedback = [{"parameter": "ride_height", "note": "Stability."},
                         {"parameter": "suspension", "note": "Braking stability."}]
        self.handoff = build_practice_handoff_v116(self.sessions, self.feedback)
        setup = {"front_wing": 70, "rear_wing": 65, "ride_height": 72,
                 "suspension": 69, "differential": 67, "brake_balance": 74}
        self.inputs = []
        for i, p in enumerate(self.profiles, 1):
            self.inputs.append({"car_id": f"CAR-{i:02d}", "driver": p.driver, "team": p.team,
                "reference_lap_s": 90.0 + i * 0.01, "setup_values": dict(setup),
                "component_deltas": [
                    {"component": "driver", "delta_s": (i-9)*0.001,
                     "source": "fixture:driver", "note": "Synthetic test fixture only."},
                    {"component": "setup", "delta_s": 0.002,
                     "source": "fixture:setup", "note": "Synthetic test fixture only."}]})

    def test_builds_18_auditable_laps(self):
        out = build_qualifying_pace_v117(self.inputs, self.roster, self.handoff)
        self.assertEqual(len(out["qualifying_records"]), 18)
        self.assertEqual(len(out["audit_ledger"]), 18)
        self.assertTrue(out["contract"]["all_pace_deltas_have_provenance"])
        self.assertFalse(out["contract"]["pace_coefficients_invented"])

    def test_setup_must_be_inside_practice_intersection(self):
        bad = [dict(x) for x in self.inputs]
        bad[0] = dict(bad[0]); bad[0]["setup_values"] = dict(bad[0]["setup_values"])
        bad[0]["setup_values"]["differential"] = 71
        with self.assertRaises(ValueError):
            build_qualifying_pace_v117(bad, self.roster, self.handoff)

    def test_every_practice_tested_parameter_needs_a_chosen_value(self):
        bad = [dict(x) for x in self.inputs]
        bad[0] = dict(bad[0]); bad[0]["setup_values"] = dict(bad[0]["setup_values"])
        del bad[0]["setup_values"]["front_wing"]
        with self.assertRaises(ValueError):
            build_qualifying_pace_v117(bad, self.roster, self.handoff)

    def test_every_delta_needs_provenance(self):
        bad = [dict(x) for x in self.inputs]
        bad[0] = dict(bad[0]); bad[0]["component_deltas"] = [dict(x) for x in bad[0]["component_deltas"]]
        bad[0]["component_deltas"][0]["source"] = " "
        with self.assertRaises(ValueError):
            build_qualifying_pace_v117(bad, self.roster, self.handoff)

    def test_rejects_duplicate_component(self):
        bad = [dict(x) for x in self.inputs]
        bad[0] = dict(bad[0]); bad[0]["component_deltas"] = list(bad[0]["component_deltas"]) * 2
        with self.assertRaises(ValueError):
            build_qualifying_pace_v117(bad, self.roster, self.handoff)

    def test_rejects_incomplete_grid(self):
        with self.assertRaises(ValueError):
            build_qualifying_pace_v117(self.inputs[:-1], self.roster, self.handoff)

    def test_full_weekend_integration(self):
        out = run_grand_prix_weekend_v117(self.roster, self.sessions, self.feedback, self.inputs,
                                          race_laps=4, seed=117)
        self.assertEqual(out["version"], "V117")
        self.assertTrue(out["weekend_contract"]["v117_pace_assembly_connected"])
        self.assertTrue(out["weekend_contract"]["practice_setup_ranges_enforced"])
        self.assertTrue(out["weekend_contract"]["qualifying_pace_provenance_complete"])
        self.assertEqual(out["race"]["starting_grid"], out["qualifying"]["starting_grid"])
        self.assertEqual(out["championship"]["race_count"], 1)

if __name__ == "__main__":
    unittest.main()
