"""V442 selectable Abu Dhabi gameplay circuit tests."""
import unittest

from V442.abu_dhabi_gameplay_circuit_v442 import (
    load_abu_dhabi_gameplay_circuit_v442,
)


class AbuDhabiGameplayCircuitV442Tests(unittest.TestCase):
    def test_abu_dhabi_is_selectable_with_motion_and_duel_profiles(self):
        circuit = load_abu_dhabi_gameplay_circuit_v442()
        self.assertTrue(circuit.playable)
        self.assertEqual(circuit.motion_profile.gp, "Abu Dhabi")
        self.assertEqual(circuit.race_direction, "ANTI_CLOCKWISE")
        self.assertEqual(circuit.official_length_m, 5281.0)
        self.assertEqual(circuit.f1_corner_count, 16)
        self.assertEqual(circuit.default_laps, 58)
        self.assertEqual(circuit.quality_status, "gameplay_locked_12m_uniform_corridor")
        self.assertAlmostEqual(circuit.motion_profile.track.length,
                               circuit.track_geometry.circuit_length_m, places=6)
        self.assertIn("uniformly rescaled", circuit.motion_profile.geometry_quality_note)
        self.assertGreaterEqual(len(circuit.track_geometry.points), 500)
        self.assertTrue(all(p.width_left_m == 6.0 and p.width_right_m == 6.0
                            for p in circuit.track_geometry.points))


if __name__ == "__main__":
    unittest.main(verbosity=2)
