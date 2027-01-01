"""V449 integration regressions for the four-wheel track-limit rule."""
import unittest

from V449.integrated_four_wheel_duel_gate_v449 import (
    run_integrated_duel_probe_v449,
)


class V449IntegratedWheelGateTests(unittest.TestCase):
    def test_imola_inside_and_outside_duels_pass_both_gates(self):
        for side in ("inside", "outside"):
            with self.subTest(side=side):
                result = run_integrated_duel_probe_v449(
                    "Imola", side,
                    wheelbase_m_by_car={"C00": 2.8, "C01": 2.8},
                    axle_track_width_m_by_car={"C00": 1.6, "C01": 1.6},
                )
                self.assertTrue(result.base_probe.accepted)
                self.assertEqual(result.wheel_rule_status, "PASS")
                self.assertIsNotNone(result.wheel_audit)
                self.assertEqual(result.wheel_audit.violation_count, 0)
                self.assertTrue(result.accepted)

    def test_abu_dhabi_inside_and_outside_duels_pass_both_gates(self):
        for side in ("inside", "outside"):
            with self.subTest(side=side):
                result = run_integrated_duel_probe_v449(
                    "Abu Dhabi", side,
                    wheelbase_m_by_car={"C00": 2.8, "C01": 2.8},
                    axle_track_width_m_by_car={"C00": 1.6, "C01": 1.6},
                )
                self.assertTrue(result.base_probe.accepted)
                self.assertEqual(result.wheel_rule_status, "PASS")
                self.assertIsNotNone(result.wheel_audit)
                self.assertEqual(result.wheel_audit.violation_count, 0)
                self.assertTrue(result.accepted)

    def test_zandvoort_is_not_falsely_certified_without_track_widths(self):
        for side in ("inside", "outside"):
            with self.subTest(side=side):
                result = run_integrated_duel_probe_v449("Zandvoort", side)
                self.assertTrue(result.base_probe.accepted)
                self.assertIsNone(result.wheel_audit)
                self.assertEqual(
                    result.wheel_rule_status, "NOT_ASSESSABLE_TRACK_WIDTHS_UNKNOWN"
                )
                self.assertFalse(result.accepted)

    def test_missing_vehicle_dimensions_are_not_fabricated_or_passed(self):
        result = run_integrated_duel_probe_v449("Imola", "inside")
        self.assertTrue(result.base_probe.accepted)
        self.assertIsNone(result.wheel_audit)
        self.assertEqual(result.wheel_rule_status, "NOT_ASSESSABLE_VEHICLE_DIMENSIONS_UNKNOWN")
        self.assertFalse(result.accepted)

    def test_invalid_circuit_and_side_are_rejected(self):
        with self.assertRaises(ValueError):
            run_integrated_duel_probe_v449("Unknown GP", "inside")
        with self.assertRaises(ValueError):
            run_integrated_duel_probe_v449("Imola", "middle")


if __name__ == "__main__":
    unittest.main(verbosity=2)
