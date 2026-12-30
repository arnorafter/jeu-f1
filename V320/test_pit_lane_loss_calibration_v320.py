import unittest

from V320.pit_lane_loss_calibration_v320 import (
    TYRE_CHANGE_REFERENCE_S, build_pit_lane_losses_v320, get_pit_lane_loss_v320,
)
from V114.f1_new_game_setup_v114 import OFFICIAL_GPS


class PitLaneLossV320Tests(unittest.TestCase):
    def test_exact_18_gp_coverage_and_positive_finite_values(self):
        values = build_pit_lane_losses_v320()
        self.assertEqual(set(values), set(OFFICIAL_GPS))
        self.assertEqual(len(values), 18)
        self.assertTrue(all(type(value) is float and 0 < value < 40 for value in values.values()))

    def test_every_value_has_provenance_and_excludes_stationary_change(self):
        for gp in OFFICIAL_GPS:
            row = get_pit_lane_loss_v320(gp)
            self.assertEqual(row["value_scope"], "pit_lane_time_loss_excluding_stationary_tyre_change")
            self.assertEqual(row["tyre_change_reference_s"], TYRE_CHANGE_REFERENCE_S)
            self.assertTrue(row["url"].startswith("https://"))
            self.assertGreater(row["reference_total_s"], row["pit_lane_loss_s"])
            self.assertAlmostEqual(
                row["reference_total_s"] - TYRE_CHANGE_REFERENCE_S,
                row["pit_lane_loss_s"],
            )

    def test_nurburgring_2020_provenance_points_to_eifel_gp_not_tuscan_gp(self):
        row = get_pit_lane_loss_v320("Nürburgring")
        self.assertIn("/2020/races/1055/eifel/pit-stop-summary", row["url"])
        self.assertNotIn("tuscan-grand-prix", row["url"])

    def test_unknown_gp_is_rejected(self):
        with self.assertRaises(KeyError):
            get_pit_lane_loss_v320("Monaco")


if __name__ == "__main__":
    unittest.main(verbosity=2)
