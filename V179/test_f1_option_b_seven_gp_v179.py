import json
import unittest
from pathlib import Path

from V179.f1_option_b_seven_gp_v179 import WEIGHTS, compute_option_b_seven_gp_v179

DATA = json.loads(Path(__file__).with_name("option_b_seven_gp_v179.json").read_text(encoding="utf-8"))


class V179OptionBTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.result = compute_option_b_seven_gp_v179(DATA)

    def test_eighteen_game_pilots_and_seven_gp_only(self):
        self.assertEqual(self.result["pilot_count"], 18)
        self.assertEqual(self.result["circuits"], 7)
        self.assertFalse(self.result["full_18gp_result"])

    def test_four_generated_traits_are_centered_at_75(self):
        for k in ("FP", "FM", "AP", "AM"):
            vals = [p[k] for p in DATA["pilot_scores"]]
            self.assertEqual(sum(vals), 1350)
            self.assertEqual(sum(vals) / 18, 75.0)

    def test_existing_vr_vl_notes_are_preserved(self):
        expected_vr = [65,68,95,68,65,95,92,92,96,68,68,68,69,68,67,96,64,94]
        expected_vl = [64,68,68,69,65,68,69,70,68,68,69,93,68,67,68,64,64,65]
        self.assertEqual([p["VR"] for p in DATA["pilot_scores"]], expected_vr)
        self.assertEqual([p["VL"] for p in DATA["pilot_scores"]], expected_vl)

    def test_option_b_weights_balance_family_totals(self):
        self.assertEqual(WEIGHTS["FP"] + WEIGHTS["FM"] + WEIGHTS["AP"], 7)
        self.assertEqual(WEIGHTS["VR"] + WEIGHTS["VL"] + WEIGHTS["AM"], 7)

    def test_gp_amplitude_target_and_range(self):
        self.assertAlmostEqual(self.result["mean_gp_amplitude_s"], 0.333, places=9)
        self.assertGreaterEqual(min(self.result["amplitude_by_gp_s"].values()), 0.27)
        self.assertLessEqual(max(self.result["amplitude_by_gp_s"].values()), 0.45)

    def test_each_gp_is_centered_zero_sum(self):
        for c in ("Bahrain", "Silverstone", "Spa", "Canada", "Japan", "Monza", "Austria"):
            self.assertAlmostEqual(sum(self.result["deltas"][p["pilot"]][c] for p in DATA["pilot_scores"]), 0.0, places=10)

    def test_negative_is_gain_positive_is_loss_and_no_gp_preference(self):
        self.assertEqual(DATA["formula"]["sign"], "negative = time gain; positive = time loss.")
        self.assertEqual(DATA["formula"]["gp_preference_coefficient"], "none")
        self.assertFalse(DATA["governance"]["coefficients_outside_option_b_changed"])


if __name__ == "__main__":
    unittest.main()
