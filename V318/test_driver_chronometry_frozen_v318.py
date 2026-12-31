import unittest
from V304.driver_chronometric_v2_v304 import DRIVER_SCORES_V2
from V318.driver_chronometry_frozen_v318 import (
    COEFFICIENTS_V318, DRIVER_SCORES_V318, audit_frozen_calibration_v318,
    build_frozen_18x18_matrix_v318, calculate_driver_gp_delta_v318,
)
class TestFrozenDriverChronometryV318(unittest.TestCase):
    def test_audit_and_coefficient_sum(self):
        r=audit_frozen_calibration_v318()
        self.assertEqual(r["status"],"user_approved_frozen")
        self.assertEqual((r["driver_count"],r["gp_count"],r["driver_gp_rows"]),(18,18,324))
        self.assertAlmostEqual(sum(COEFFICIENTS_V318.values()),0.009,places=12)
    def test_only_hamilton_and_antonelli_changed_and_totals_preserved(self):
        self.assertEqual(set(DRIVER_SCORES_V318),set(DRIVER_SCORES_V2))
        for d in DRIVER_SCORES_V2:
            self.assertEqual(sum(DRIVER_SCORES_V318[d].values()),525)
            if d not in ("Lewis Hamilton","Kimi Antonelli"):
                self.assertEqual(DRIVER_SCORES_V318[d],DRIVER_SCORES_V2[d])
        self.assertEqual(DRIVER_SCORES_V318["Lewis Hamilton"],{"FP":78,"FM":78,"VR":78,"VL":70,"AP":71,"AM":83,"R":67})
        self.assertEqual(DRIVER_SCORES_V318["Kimi Antonelli"],{"FP":70,"FM":70,"VR":75,"VL":70,"AP":82,"AM":83,"R":75})
    def test_gp_delta_and_r_exclusion(self):
        r=calculate_driver_gp_delta_v318("Lewis Hamilton","Monza")
        self.assertEqual(len(r["trait_contributions_s_per_lap"]),6)
        self.assertFalse(r["reflexes_used_in_chronometry"])
        self.assertAlmostEqual(r["total_driver_delta_s_per_lap"],r["chrono_delta_s_per_lap"]+r["affinity_delta_s_per_lap"])\n        self.assertAlmostEqual(r["affinity_delta_s_per_lap"], -0.15 * r["affinity_code"], places=12)
    def test_matrix_has_324_rows(self):
        r=build_frozen_18x18_matrix_v318()
        self.assertEqual(r["driver_gp_row_count"],324)
        self.assertEqual(len(r["season_totals"]),18)
        self.assertAlmostEqual(r["spread_s_per_gp"],r["cumulative_spread_s"]/18,places=12)
if __name__=="__main__": unittest.main()
