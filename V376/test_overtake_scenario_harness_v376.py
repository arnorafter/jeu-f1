import unittest
from pathlib import Path

from full_calendar_track_catalogue_v375 import load_full_calendar_tracks_v375
from simple_inside_outside_v374 import TrackSideV374
from track_orientation_audit_v375 import load_orientation_records_v375
from track_geometry_v375 import TrackGeometryV375
from overtake_scenario_harness_v376 import (
    find_corner_sample_v376, find_corner_samples_by_direction_v376,
    run_inside_overtake_scenario_v376,
    run_selected_overtake_scenarios_v376,
)


ROOT = Path(__file__).resolve().parents[1]


class OvertakeScenarioHarnessV376Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tracks = load_full_calendar_tracks_v375(
            ROOT / "V141/tumftm_track_centerlines_v141.json",
            ROOT / "V361/expanded_missing_circuit_centerlines_v361.json",
        )
        cls.orientation = load_orientation_records_v375(
            ROOT / "V375/track_orientation_status_v375.json"
        )

    def test_selected_circuits_are_present_and_orientation_verified(self):
        self.assertIn("Imola", self.tracks)
        self.assertIn("Hockenheim", self.tracks)
        self.assertEqual(len(self.orientation), 18)
        for circuit in ("Imola", "Hockenheim"):
            self.assertEqual(
                self.orientation[circuit].status,
                "SOURCE_ORDER_IS_RACE_DIRECTION",
            )

    def test_real_geometry_finds_a_corner_on_both_selected_tracks(self):
        for circuit in ("Imola", "Hockenheim"):
            with self.subTest(circuit=circuit):
                distance, direction = find_corner_sample_v376(self.tracks[circuit].geometry)
                self.assertGreaterEqual(distance, 0.0)
                self.assertLess(distance, self.tracks[circuit].geometry.circuit_length_m)
                self.assertIn(direction.value, ("LEFT", "RIGHT"))

    def test_both_left_and_right_corners_are_classified_when_present(self):
        for circuit in ("Imola", "Hockenheim"):
            with self.subTest(circuit=circuit):
                found = find_corner_samples_by_direction_v376(
                    self.tracks[circuit].geometry, samples=2400
                )
                self.assertEqual(set(found), {
                    __import__("simple_inside_outside_v374").TurnDirectionV374.LEFT,
                    __import__("simple_inside_outside_v374").TurnDirectionV374.RIGHT,
                })

    def test_inside_attacker_gets_space_but_not_automatic_position(self):
        scenarios = run_selected_overtake_scenarios_v376(self.tracks)
        self.assertEqual(set(scenarios), {"Imola", "Hockenheim"})
        for circuit, scenario in scenarios.items():
            with self.subTest(circuit=circuit):
                decision = scenario.decision
                self.assertEqual(decision.attacker_side, TrackSideV374.INSIDE)
                self.assertEqual(decision.defender_side, TrackSideV374.OUTSIDE)
                self.assertTrue(decision.outside_driver_must_leave_space)
                self.assertFalse(decision.outside_driver_must_concede_position)
                self.assertTrue(decision.both_drivers_may_continue_side_by_side)

    def test_no_confirmed_engagement_means_no_space_duty(self):
        for circuit in ("Imola", "Hockenheim"):
            with self.subTest(circuit=circuit):
                scenario = run_inside_overtake_scenario_v376(
                    self.tracks[circuit], engagement_confirmed=False
                )
                self.assertFalse(scenario.decision.outside_driver_must_leave_space)
                self.assertFalse(scenario.decision.outside_driver_must_concede_position)

    def test_width_availability_is_not_fabricated(self):
        self.assertFalse(self.tracks["Imola"].widths_available)
        self.assertTrue(self.tracks["Hockenheim"].widths_available)
        imola = run_inside_overtake_scenario_v376(self.tracks["Imola"])
        hockenheim = run_inside_overtake_scenario_v376(self.tracks["Hockenheim"])
        self.assertFalse(imola.source_widths_available)
        self.assertTrue(hockenheim.source_widths_available)


if __name__ == "__main__":
    unittest.main(verbosity=2)
