"""V445 — consolidated three-circuit duel corridor readiness audit.

This test distinguishes locked gameplay corridors from
production-certified track limits. It does not infer local widths or promote
any of the three circuits to production certification.
"""
import unittest

from V440.imola_gameplay_circuit_v440 import load_imola_gameplay_circuit_v440
from V442.abu_dhabi_gameplay_circuit_v442 import load_abu_dhabi_gameplay_circuit_v442
from V415.three_circuit_duel_adapter_v415 import SUPPORTED_CIRCUITS
from V444.zandvoort_provisional_corridor_v444 import (
    QUALITY_STATUS as ZANDVOORT_STATUS,
    load_zandvoort_provisional_corridor_v444,
)


class ThreeCircuitCorridorReadinessV445Tests(unittest.TestCase):
    def test_all_three_profiles_load_with_locked_gameplay_widths(self):
        abu = load_abu_dhabi_gameplay_circuit_v442()
        imola = load_imola_gameplay_circuit_v440()
        zandvoort = load_zandvoort_provisional_corridor_v444()

        profiles = (
            ("Abu Dhabi", abu.track_geometry, abu.quality_status, 6.0),
            ("Imola", imola.track_geometry, imola.quality_status, 4.5),
            ("Zandvoort", zandvoort.geometry, zandvoort.quality_status, 5.0),
        )
        for name, loaded_geometry, quality_status, expected_half_width in profiles:
            with self.subTest(circuit=name):
                geometry = getattr(loaded_geometry, "geometry", loaded_geometry)
                self.assertGreater(len(geometry.points), 50)
                self.assertIn("gameplay_locked", quality_status)
                self.assertTrue(all(
                    point.width_left_m == expected_half_width
                    and point.width_right_m == expected_half_width
                    for point in geometry.points
                ), f"{name}: corridor must remain explicit and uniform")

        self.assertEqual(abu.official_length_m, 5281.0)
        self.assertEqual(imola.official_length_m, 4909.0)
        self.assertEqual(zandvoort.official_length_m, 4259.0)
        self.assertEqual(zandvoort.quality_status, ZANDVOORT_STATUS)

    def test_locked_gameplay_corridors_are_not_misreported_as_certified_limits(self):
        abu = load_abu_dhabi_gameplay_circuit_v442()
        imola = load_imola_gameplay_circuit_v440()
        zandvoort = load_zandvoort_provisional_corridor_v444()

        self.assertIn("gameplay_locked", abu.quality_status)
        self.assertIn("gameplay_locked", imola.quality_status)
        self.assertIn("gameplay_locked", zandvoort.quality_status)
        for profile in (abu, imola, zandvoort):
            self.assertTrue(profile.gameplay_corridor_locked)
            self.assertTrue(profile.gameplay_usable)
            self.assertFalse(profile.production_track_limits_certified)
        self.assertFalse(zandvoort.production_track_limits_certified)
        self.assertEqual(zandvoort.reference_year, 2015)
        self.assertEqual(zandvoort.total_assumed_width_m, 10.0)
        self.assertEqual(imola.track_geometry.quality_status,
                         "gameplay_locked_9m_uniform_corridor")

    def test_three_circuit_inventory_is_exact_and_no_width_is_implicit(self):
        self.assertEqual(SUPPORTED_CIRCUITS, ("Abu Dhabi", "Zandvoort", "Imola"))
        for circuit in (
            load_abu_dhabi_gameplay_circuit_v442().track_geometry,
            load_imola_gameplay_circuit_v440().track_geometry.geometry,
            load_zandvoort_provisional_corridor_v444().geometry,
        ):
            self.assertTrue(all(
                point.width_left_m is not None and point.width_right_m is not None
                for point in circuit.points
            ))


if __name__ == "__main__":
    unittest.main(verbosity=2)
