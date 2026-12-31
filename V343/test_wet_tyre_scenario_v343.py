import unittest

from V343.wet_tyre_scenario_v343 import (
    WetTyreScenarioErrorV343,
    analyse_wet_tyre_scenario_v343,
)


class WetTyreScenarioV343Tests(unittest.TestCase):
    def test_classifies_slick_intermediate_and_wet_windows(self):
        result = analyse_wet_tyre_scenario_v343("Belgique", [
            {"lap": 1, "rainfall": "NONE", "track_wetness": 10},
            {"lap": 2, "rainfall": "RAIN", "track_wetness": 45},
            {"lap": 3, "rainfall": "RAIN", "track_wetness": 80},
        ])
        self.assertEqual([row["candidate_compounds"] for row in result["laps"]],
                         [["SLICK"], ["INTERMEDIATE"], ["WET"]])
        self.assertEqual(result["compound_candidate_transition_count"], 2)

    def test_preserves_ambiguous_transition_windows(self):
        result = analyse_wet_tyre_scenario_v343("Belgique", [
            {"lap": 1, "rainfall": "RAIN", "track_wetness": 25},
            {"lap": 2, "rainfall": "RAIN", "track_wetness": 65},
        ])
        self.assertEqual(result["laps"][0]["candidate_compounds"], ["SLICK", "INTERMEDIATE"])
        self.assertEqual(result["laps"][1]["candidate_compounds"], ["INTERMEDIATE", "WET"])
        self.assertTrue(all(row["decision_status"] == "AMBIGUOUS" for row in result["laps"]))

    def test_track_can_remain_wet_after_rain_stops(self):
        result = analyse_wet_tyre_scenario_v343("Belgique", [
            {"lap": 1, "rainfall": "RAIN", "track_wetness": 82},
            {"lap": 2, "rainfall": "NONE", "track_wetness": 76},
        ])
        self.assertEqual(result["laps"][1]["rainfall"], "NONE")
        self.assertEqual(result["laps"][1]["candidate_compounds"], ["WET"])
        self.assertTrue(result["rainfall_and_track_wetness_are_separate_inputs"])

    def test_does_not_claim_physics_or_strategy(self):
        result = analyse_wet_tyre_scenario_v343("Belgique", [
            {"lap": 1, "rainfall": "NONE", "track_wetness": 10},
        ])
        self.assertFalse(result["wet_compound_physics_integrated"])
        self.assertFalse(result["temperature_suitability_assessed"])
        self.assertFalse(result["pit_strategy_generated"])
        self.assertFalse(result["final_compound_choice_available"])

    def test_rejects_non_contiguous_laps_invalid_wetness_and_rainfall(self):
        bad_scenarios = [
            [{"lap": 2, "rainfall": "RAIN", "track_wetness": 50}],
            [{"lap": 1, "rainfall": "RAIN", "track_wetness": 101}],
            [{"lap": 1, "rainfall": "MAYBE", "track_wetness": 50}],
            [{"lap": 1, "rainfall": "RAIN", "track_wetness": True}],
        ]
        for rows in bad_scenarios:
            with self.subTest(rows=rows), self.assertRaises(WetTyreScenarioErrorV343):
                analyse_wet_tyre_scenario_v343("Belgique", rows)

    def test_rejects_gp_mismatch(self):
        with self.assertRaisesRegex(WetTyreScenarioErrorV343, "does not match"):
            analyse_wet_tyre_scenario_v343("Belgique", {"gp": "Monza", "timeline": [
                {"lap": 1, "rainfall": "RAIN", "track_wetness": 50},
            ]})


if __name__ == "__main__":
    unittest.main()
