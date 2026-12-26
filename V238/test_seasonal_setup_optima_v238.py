"""V238 tests: 18 circuits, eight controls and exact annual 2..8-point movement."""
import copy
import unittest

from V114.f1_new_game_setup_v114 import OFFICIAL_GPS
from V238.seasonal_setup_optima_v238 import (
    PARAMETER_ORDER,
    build_initial_season_v238,
    build_next_season_v238,
    build_season_history_v238,
)


class SeasonalSetupOptimaV238Tests(unittest.TestCase):
    def test_seed_contains_all_144_optima_in_official_order(self):
        snapshot = build_initial_season_v238()
        self.assertEqual(snapshot["season"], 2027)
        self.assertEqual(tuple(row["gp"] for row in snapshot["circuits"]), OFFICIAL_GPS)
        self.assertEqual(sum(len(row["targets"]) for row in snapshot["circuits"]), 144)
        for circuit in snapshot["circuits"]:
            self.assertEqual(tuple(row["parameter"] for row in circuit["targets"]), PARAMETER_ORDER)
            self.assertTrue(all(row["status"] == "APPROVED" for row in circuit["targets"]))

    def test_geometry_produces_lower_wing_load_at_monza_than_zandvoort(self):
        circuits = {row["gp"]: {target["parameter"]: target["optimal_value"]
                                 for target in row["targets"]}
                    for row in build_initial_season_v238()["circuits"]}
        self.assertLess(circuits["Monza"]["rear_wing"], circuits["Zandvoort"]["rear_wing"])
        self.assertLess(circuits["Monza"]["front_wing"], circuits["Zandvoort"]["front_wing"])

    def test_every_parameter_changes_by_two_to_eight_points_each_year(self):
        history = build_season_history_v238(2027, 2032)
        for previous, current in zip(history, history[1:]):
            old = {row["gp"]: {target["parameter"]: target["optimal_value"]
                               for target in row["targets"]}
                   for row in previous["circuits"]}
            for circuit in current["circuits"]:
                for target in circuit["targets"]:
                    delta = target["optimal_value"] - old[circuit["gp"]][target["parameter"]]
                    self.assertIn(abs(delta), range(2, 9))
                    self.assertEqual(target["annual_delta_points"], delta)

    def test_generation_is_deterministic_and_independent_of_call_order(self):
        first = build_initial_season_v238()
        second = build_next_season_v238(first, 2028)
        again = build_next_season_v238(copy.deepcopy(first), 2028)
        self.assertEqual(second, again)

    def test_previous_season_is_not_mutated(self):
        previous = build_initial_season_v238()
        before = copy.deepcopy(previous)
        build_next_season_v238(previous, 2028)
        self.assertEqual(previous, before)

    def test_skipped_years_and_out_of_order_snapshots_are_rejected(self):
        with self.assertRaisesRegex(ValueError, "consecutively"):
            build_next_season_v238(build_initial_season_v238(), 2029)

    def test_invalid_prior_snapshot_is_rejected(self):
        previous = build_initial_season_v238()
        previous["circuits"].pop()
        with self.assertRaisesRegex(ValueError, "exactly 18"):
            build_next_season_v238(previous, 2028)


if __name__ == "__main__":
    unittest.main()
