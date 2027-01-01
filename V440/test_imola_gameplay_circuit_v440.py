"""V440 selectable Imola gameplay circuit tests."""
import unittest

from V440.imola_gameplay_circuit_v440 import load_imola_gameplay_circuit_v440


class ImolaGameplayCircuitV440Tests(unittest.TestCase):
    def test_imola_is_selectable_with_motion_and_duel_profiles(self):
        circuit = load_imola_gameplay_circuit_v440()
        self.assertTrue(circuit.playable)
        self.assertEqual(circuit.motion_profile.gp, "Imola")
        self.assertEqual(circuit.race_direction, "ANTI_CLOCKWISE")
        self.assertEqual(circuit.official_length_m, 4909.0)
        self.assertEqual(circuit.f1_corner_count, 19)
        self.assertEqual(circuit.default_laps, 63)
        self.assertEqual(circuit.quality_status, "gameplay_locked_9m_uniform_corridor")
        self.assertEqual(circuit.track_geometry.quality_status,
                         "gameplay_locked_9m_uniform_corridor")
        self.assertEqual(len(circuit.track_geometry.geometry.points), 83)


if __name__ == "__main__":
    unittest.main(verbosity=2)
