import unittest

from V155.f1_geometric_duel_resolution_v155 import GeometricDuelResultV155
from V462.duel_result_signal_adapter_v462 import duel_results_to_signals_v462


def result(outcome="PASS_COMPLETED", exit_gap=0.25):
    return GeometricDuelResultV155(
        lap=4, window_id="T1", attacker_car_id="CAR-02",
        defender_car_id="CAR-01", entry_gap_s=0.42,
        exit_order_gap_s=exit_gap, outcome=outcome,
        attack_rating=82.0, defense_rating=77.0,
        rating_margin=5.0, evidence="SIMULATION_GENERATED|ENTRY_AND_EXIT_CROSSING_ORDER",
    )


class DuelResultSignalAdapterV462Tests(unittest.TestCase):
    def test_completed_pass_maps_to_overtake_confirmed(self):
        signal, = duel_results_to_signals_v462([result()])
        self.assertEqual(signal.kind, "OVERTAKE_CONFIRMED")
        self.assertEqual(signal.facts["attacker_id"], "CAR-02")
        self.assertEqual(signal.facts["defender_id"], "CAR-01")
        self.assertEqual(signal.facts["outcome"], "PASS_COMPLETED")

    def test_defended_duel_maps_to_defence_confirmed(self):
        signal, = duel_results_to_signals_v462([result("DEFENDED", -0.1)])
        self.assertEqual(signal.kind, "DEFENCE_CONFIRMED")
        self.assertEqual(signal.facts["outcome"], "DEFENDED")

    def test_rejects_outcome_not_supported_by_geometric_resolver(self):
        with self.assertRaises(ValueError):
            duel_results_to_signals_v462([result("FAILED_ATTACK", -0.1)])

    def test_rejects_inconsistent_exit_order(self):
        with self.assertRaises(ValueError):
            duel_results_to_signals_v462([result("DEFENDED", 0.1)])

    def test_rejects_duplicate_pair_in_same_window(self):
        with self.assertRaises(ValueError):
            duel_results_to_signals_v462([result(), result()])


if __name__ == "__main__":
    unittest.main()
