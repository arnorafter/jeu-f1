import unittest

from V143.f1_real_multi_circuit_portion_timing_pilot_v143 import build_real_multi_circuit_portion_timing_pilot_v143


class V143RealMultiCircuitPortionTimingTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.report = build_real_multi_circuit_portion_timing_pilot_v143()

    def test_three_real_circuits_and_eighteen_dry_laps_are_processed(self):
        report = self.report
        self.assertEqual(report["pilot_version"], "V143")
        self.assertEqual(report["conclusion"]["circuits_processed"], 3)
        self.assertEqual(report["conclusion"]["selected_laps_processed"], 18)
        self.assertEqual({row["circuit"] for row in report["circuits"]},
                         {"Australie", "États-Unis (COTA)", "Monza"})

    def test_each_lap_reconciles_time_and_has_projection_diagnostics(self):
        for circuit in self.report["circuits"]:
            self.assertEqual(circuit["selected_lap_count"], 6)
            self.assertGreater(circuit["track_point_count"], 800)
            self.assertGreater(circuit["portion_count"], 10)
            self.assertLess(circuit["alignment"]["rmse_m"], 20.0)
            for lap in circuit["laps"]:
                self.assertTrue(lap["time_conserved"])
                self.assertAlmostEqual(lap["allocated_elapsed_s"], lap["official_lap_s"], places=3)
                self.assertGreater(lap["portion_count_with_time"], 0)
                self.assertGreaterEqual(lap["mean_gps_projection_error_m"], 0)

    def test_category_times_reconcile_and_production_remains_unchanged(self):
        for circuit in self.report["circuits"]:
            self.assertAlmostEqual(
                sum(circuit["mean_category_time_s"].values()),
                circuit["mean_category_time_total_s"],
                places=6,
            )
        conclusion = self.report["conclusion"]
        self.assertFalse(conclusion["production_coefficients_changed"])
        self.assertFalse(conclusion["v132_provisional_speeds_replaced"])
        self.assertFalse(conclusion["simulation_started"])


if __name__ == "__main__":
    unittest.main()
