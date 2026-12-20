import unittest

from f1_driver_ai_v51 import DriverProfileV51
from f1_race_physics_v40 import CircuitProfile
from f1_simplified_engine_inputs_v116 import (
    build_all_simplified_circuit_profiles_v116,
    build_simplified_circuit_profile_v116,
    load_driver_profiles_v116,
)


class V116EngineInputAdapterTests(unittest.TestCase):
    def test_official_v53_rows_become_18_validated_v51_profiles(self):
        profiles = load_driver_profiles_v116()
        self.assertEqual(len(profiles), 18)
        self.assertTrue(all(isinstance(profile, DriverProfileV51) for profile in profiles))
        self.assertEqual({profile.team for profile in profiles}, {"Ferrari", "McLaren", "Mercedes", "Benetton", "Williams", "Red Bull"})

    def test_all_18_geometry_rows_become_v40_simplified_circuit_profiles(self):
        profiles = build_all_simplified_circuit_profiles_v116()
        self.assertEqual(len(profiles), 18)
        self.assertTrue(all(isinstance(profile, CircuitProfile) for profile in profiles))
        self.assertEqual(profiles[0].name, "Yas Marina Circuit")
        self.assertAlmostEqual(profiles[0].lap_distance_km, 5.292749, places=5)
        self.assertTrue(all(profile.abrasion_index == 1.0 for profile in profiles))
        self.assertTrue(all(profile.reference_track_temp_c == 30.0 for profile in profiles))

    def test_unknown_gp_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "unknown GP"):
            build_simplified_circuit_profile_v116("Monaco")


if __name__ == "__main__":
    unittest.main()
