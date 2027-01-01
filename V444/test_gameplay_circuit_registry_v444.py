"""V444 registry tests for the existing playable circuit profiles."""
import unittest

from V444.gameplay_circuit_registry_v444 import (
    available_gameplay_circuits_v444,
    load_gameplay_circuit_v444,
)


class GameplayCircuitRegistryV444Tests(unittest.TestCase):
    def test_registry_lists_only_profiles_with_real_loaders(self):
        self.assertEqual(available_gameplay_circuits_v444(), ("Abu Dhabi", "Imola"))

    def test_abu_dhabi_profile_is_normalized_without_changing_its_data(self):
        profile = load_gameplay_circuit_v444("abu dhabi")
        self.assertEqual(profile.name, "Abu Dhabi")
        self.assertEqual(profile.official_length_m, 5281.0)
        self.assertEqual(profile.f1_corner_count, 16)
        self.assertEqual(profile.default_laps, 58)
        self.assertEqual(profile.quality_status, "provisional_12m_uniform_corridor")
        self.assertGreaterEqual(len(profile.track_geometry.points), 500)
        self.assertAlmostEqual(profile.motion_profile.track.length,
                               profile.track_geometry.circuit_length_m, places=6)

    def test_imola_profile_is_normalized_without_changing_its_data(self):
        profile = load_gameplay_circuit_v444("IMOLA")
        self.assertEqual(profile.name, "Imola")
        self.assertEqual(profile.official_length_m, 4909.0)
        self.assertEqual(profile.f1_corner_count, 19)
        self.assertEqual(profile.default_laps, 63)
        self.assertEqual(profile.quality_status, "provisional_9m_uniform_corridor")
        self.assertEqual(len(profile.track_geometry.points), 83)

    def test_unknown_circuit_fails_closed_instead_of_fabricating_geometry(self):
        with self.assertRaisesRegex(ValueError, "no playable gameplay profile"):
            load_gameplay_circuit_v444("Monaco")


if __name__ == "__main__":
    unittest.main(verbosity=2)
