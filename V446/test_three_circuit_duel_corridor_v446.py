"""V446 — unified three-circuit duel corridor integration guards."""
import unittest

from V446.three_circuit_duel_corridor_v446 import (
    SUPPORTED_CIRCUITS_V446, load_duel_circuit_corridor_v446,
)


class ThreeCircuitDuelCorridorV446Tests(unittest.TestCase):
    def test_all_three_profiles_are_reachable_through_one_entry_point(self):
        expected = {
            "Abu Dhabi": ("V442", "gameplay_locked_12m_uniform_corridor"),
            "Imola": ("V440/V394", "gameplay_locked_9m_uniform_corridor"),
            "Zandvoort": (
                "V444/V415/V406",
                "gameplay_locked_10m_uniform_assumption",
            ),
        }
        self.assertEqual(SUPPORTED_CIRCUITS_V446, ("Abu Dhabi", "Imola", "Zandvoort"))
        for name, (source, status) in expected.items():
            with self.subTest(circuit=name):
                loaded = load_duel_circuit_corridor_v446(name)
                self.assertEqual(loaded.source_version, source)
                self.assertEqual(loaded.quality_status, status)
                self.assertTrue(loaded.gameplay_usable)
                self.assertTrue(loaded.gameplay_corridor_locked)
                self.assertFalse(loaded.production_track_limits_certified)
                self.assertNotEqual(
                    loaded.gameplay_corridor_locked,
                    loaded.production_track_limits_certified,
                )
                self.assertGreater(len(loaded.geometry.points), 50)

    def test_production_mode_fails_closed_for_all_three_provisional_corridors(self):
        for name in SUPPORTED_CIRCUITS_V446:
            with self.subTest(circuit=name):
                with self.assertRaisesRegex(ValueError, "station-local surveyed track edges"):
                    load_duel_circuit_corridor_v446(
                        name, require_production_certified=True
                    )

    def test_unknown_circuit_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "unsupported duel circuit"):
            load_duel_circuit_corridor_v446("Unknown")


if __name__ == "__main__":
    unittest.main(verbosity=2)
