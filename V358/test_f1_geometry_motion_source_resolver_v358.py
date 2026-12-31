import unittest

from V114.f1_new_game_setup_v114 import OFFICIAL_GPS
from V358.f1_geometry_motion_source_resolver_v358 import (
    PLANNED_CIRCUIT_CONFIGURATIONS_V358,
    V141_TO_OFFICIAL_V358,
    build_geometry_motion_source_inventory_v358,
    build_motion_track_profile_v358,
)


class GeometryMotionSourceResolverV358Tests(unittest.TestCase):
    def test_v223_source_covers_all_18_official_circuits_including_two_german_entries(self):
        self.assertEqual(len(OFFICIAL_GPS), 18)
        for circuit in OFFICIAL_GPS:
            with self.subTest(circuit=circuit):
                result = build_motion_track_profile_v358(
                    circuit, source_kind="ordered_portions_v223"
                )
                self.assertEqual(result.circuit, circuit)
                self.assertEqual(result.calibration_status, "PROVISIONAL_EXPLORATORY_ONLY")
                self.assertEqual(result.geometry_source, "V132_ORDERED_PORTIONS_18_CIRCUITS")
                self.assertGreater(result.track.length, 0)
                self.assertGreaterEqual(len(result.track.points), 3)
        self.assertIn("Hockenheim", OFFICIAL_GPS)
        self.assertIn("Nürburgring", OFFICIAL_GPS)

    def test_v141_source_maps_exactly_12_available_centerlines(self):
        self.assertEqual(len(V141_TO_OFFICIAL_V358), 12)
        for circuit in V141_TO_OFFICIAL_V358.values():
            with self.subTest(circuit=circuit):
                result = build_motion_track_profile_v358(
                    circuit,
                    source_kind="centerline_v141_modelled",
                    max_lateral_accel_mps2=18.0,
                    max_speed_kmh=330.0,
                )
                self.assertEqual(result.geometry_source, "V141_TUMFTM_EXTERNAL_CENTERLINE_SOURCE")
                self.assertEqual(result.provenance, "MODELLED_GEOMETRY_NOT_EMPIRICAL")
                self.assertEqual(
                    result.calibration_status,
                    "MODEL_ASSUMPTIONS_ONLY_NOT_PRODUCTION_CALIBRATION",
                )
                self.assertEqual(result.modelling_assumptions["max_lateral_accel_mps2"], 18.0)

    def test_v141_requires_explicit_modelling_assumptions(self):
        with self.assertRaisesRegex(ValueError, "explicit"):
            build_motion_track_profile_v358(
                "Monza", source_kind="centerline_v141_modelled"
            )

    def test_v141_missing_circuit_does_not_silently_fall_back_to_v223(self):
        with self.assertRaisesRegex(ValueError, "no V141 centerline"):
            build_motion_track_profile_v358(
                "Hockenheim",
                source_kind="centerline_v141_modelled",
                max_lateral_accel_mps2=18.0,
                max_speed_kmh=330.0,
            )

    def test_v223_rejects_v162_assumptions_instead_of_mixing_sources(self):
        with self.assertRaisesRegex(ValueError, "do not apply"):
            build_motion_track_profile_v358(
                "Monza",
                source_kind="ordered_portions_v223",
                max_lateral_accel_mps2=18.0,
                max_speed_kmh=330.0,
            )

    def test_inventory_keeps_simplified_external_and_modelled_sources_distinct(self):
        inventory = build_geometry_motion_source_inventory_v358()
        self.assertEqual(inventory["official_calendar_count"], 18)
        self.assertEqual(inventory["sources"]["V115"]["count"], 18)
        self.assertFalse(inventory["sources"]["V115"]["usable_as_local_motion_speed_profile"])
        self.assertEqual(inventory["sources"]["V141"]["count"], 12)
        self.assertEqual(inventory["sources"]["V132"]["count"], 18)
        self.assertEqual(inventory["sources"]["V223"]["count"], 18)
        self.assertTrue(inventory["no_silent_fallback"])
        self.assertTrue(inventory["no_production_calibration_claim"])

    def test_two_monaco_configurations_are_planned_but_not_in_current_18(self):
        self.assertEqual(len(OFFICIAL_GPS), 18)
        self.assertIn("Hockenheim", OFFICIAL_GPS)
        self.assertIn("Nürburgring", OFFICIAL_GPS)
        self.assertEqual(
            [row["name"] for row in PLANNED_CIRCUIT_CONFIGURATIONS_V358],
            ["Monaco classique", "Monaco redessiné"],
        )
        self.assertTrue(
            all(not row["counts_toward_current_official_calendar"]
                for row in PLANNED_CIRCUIT_CONFIGURATIONS_V358)
        )
        inventory = build_geometry_motion_source_inventory_v358()
        planned = inventory["planned_future_configurations"]
        self.assertEqual(planned["count"], 2)
        self.assertEqual(planned["eventual_configuration_count_if_both_are_integrated"], 20)
        self.assertTrue(planned["does_not_modify_current_official_calendar"])
        self.assertEqual(inventory["official_calendar_count"], 18)


if __name__ == "__main__":
    unittest.main(verbosity=2)
