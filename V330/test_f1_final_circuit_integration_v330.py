import unittest

from V114.f1_new_game_setup_v114 import OFFICIAL_GPS
from V130.f1_circuit_base_chrono_v130 import calculate_circuit_base_chrono_v130
from V133.f1_detailed_chrono_api_v133 import build_detailed_base_chrono_api_payload_v133
from V330.f1_final_circuit_integration_v330 import (
    attach_circuit_decisions_v330, load_final_circuit_decisions_v330,
)


class V330FinalCircuitIntegrationTests(unittest.TestCase):
    def test_exact_18_gp_calendar_is_accepted(self):
        decisions = load_final_circuit_decisions_v330()
        self.assertEqual(set(decisions), set(OFFICIAL_GPS))
        self.assertEqual(len(decisions), 18)
        self.assertTrue(all(row["accepted_for_gameplay"] for row in decisions.values()))

    def test_existing_base_chrono_is_preserved_and_tagged(self):
        before = calculate_circuit_base_chrono_v130("Abu Dhabi")
        payload = attach_circuit_decisions_v330({
            "results": [before], "api_version": "test", "simulation_started": False,
        })
        after = payload["results"][0]
        self.assertEqual(after["base_chrono_s"], before["base_chrono_s"])
        self.assertEqual(after["segment_times_s"], before["segment_times_s"])
        self.assertEqual(after["circuit_decision"]["decision_version"], "V329")
        self.assertTrue(after["circuit_decision"]["accepted_for_gameplay"])

    def test_detailed_api_exposes_all_18_final_decisions(self):
        payload = build_detailed_base_chrono_api_payload_v133()
        self.assertEqual(payload["circuit_decision_version"], "V329")
        self.assertEqual(payload["accepted_circuit_count"], 18)
        self.assertEqual(len(payload["circuit_decisions"]), 18)
        self.assertEqual(len(payload["results"]), 18)
        self.assertTrue(all(row["circuit_decision"]["accepted_for_gameplay"] for row in payload["results"]))

    def test_team_api_exposes_final_decision_on_every_gp(self):
        payload = build_detailed_base_chrono_api_payload_v133(team="Ferrari")
        self.assertEqual(len(payload["results"]), 18)
        self.assertTrue(all(row["circuit_decision"]["accepted_for_gameplay"] for row in payload["results"]))


if __name__ == "__main__":
    unittest.main()
