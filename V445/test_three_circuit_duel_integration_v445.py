"""V445 — integrated readiness contract for the three remaining duel circuits.

This is a cross-loader integration guard, not a production homologation claim.
All three profiles must expose playable geometry while retaining their
individual locked gameplay-assumption labels and refusing to overstate track limits.
"""
import unittest

from V440.imola_gameplay_circuit_v440 import load_imola_gameplay_circuit_v440
from V442.abu_dhabi_gameplay_circuit_v442 import load_abu_dhabi_gameplay_circuit_v442
from V444.zandvoort_provisional_corridor_v444 import (
    load_zandvoort_provisional_corridor_v444,
)


class ThreeCircuitDuelIntegrationV445Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.abu_dhabi = load_abu_dhabi_gameplay_circuit_v442()
        cls.imola = load_imola_gameplay_circuit_v440()
        cls.zandvoort = load_zandvoort_provisional_corridor_v444()

    def test_all_three_profiles_load_with_nonempty_monotonic_geometry(self):
        profiles = (
            ("Abu Dhabi", self.abu_dhabi.track_geometry,
             self.abu_dhabi.motion_profile.track.length),
            ("Imola", self.imola.track_geometry.geometry,
             self.imola.motion_profile.track.length),
            ("Zandvoort", self.zandvoort.geometry, None),
        )
        for name, geometry, motion_length in profiles:
            with self.subTest(circuit=name):
                self.assertGreater(len(geometry.points), 50)
                self.assertGreater(geometry.circuit_length_m, 4000.0)
                self.assertTrue(all(
                    b.distance_m > a.distance_m
                    for a, b in zip(geometry.points, geometry.points[1:])
                ))
                if motion_length is not None:
                    self.assertAlmostEqual(
                        motion_length, geometry.circuit_length_m, delta=25.0
                    )

    def test_three_circuits_keep_distinct_provisional_quality_labels(self):
        self.assertEqual(
            self.abu_dhabi.quality_status, "gameplay_locked_12m_uniform_corridor"
        )
        self.assertEqual(
            self.imola.quality_status, "gameplay_locked_9m_uniform_corridor"
        )
        self.assertEqual(
            self.zandvoort.quality_status,
            "gameplay_locked_10m_uniform_assumption",
        )
        self.assertFalse(self.zandvoort.production_track_limits_certified)
        self.assertTrue(self.abu_dhabi.playable)
        self.assertTrue(self.imola.playable)

    def test_official_layout_metadata_is_not_confused_with_corridor_quality(self):
        self.assertEqual(
            (self.abu_dhabi.official_length_m, self.abu_dhabi.f1_corner_count,
             self.abu_dhabi.default_laps),
            (5281.0, 16, 58),
        )
        self.assertEqual(
            (self.imola.official_length_m, self.imola.f1_corner_count,
             self.imola.default_laps),
            (4909.0, 19, 63),
        )
        self.assertEqual(
            (self.zandvoort.official_length_m, self.zandvoort.corner_count,
             self.zandvoort.default_laps),
            (4259.0, 14, 72),
        )


if __name__ == "__main__":
    unittest.main(verbosity=2)
