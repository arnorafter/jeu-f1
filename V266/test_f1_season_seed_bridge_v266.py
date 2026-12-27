import copy
import unittest

from V114.f1_new_game_setup_v114 import OFFICIAL_GPS
from V117.f1_season_plan_builder_v117 import build_season_plans_v117
from V117.fixtures_v117 import synthetic_complete_input
from V265.f1_season_seeds_v265 import build_round_seeds_v265
from V266.f1_season_seed_bridge_v266 import attach_round_seeds_v266


class V266SeasonSeedBridgeTests(unittest.TestCase):
    def setUp(self):
        self.payload = synthetic_complete_input()
        # The bridge is responsible for adding seeds; remove fixture-only defaults.
        for row in self.payload["rounds"]:
            row.pop("seed", None)
        self.manifest = build_round_seeds_v265("Saison 2027")

    def test_attaches_all_18_manifest_seeds_and_builds_v117_plans(self):
        bridged = attach_round_seeds_v266(self.payload, self.manifest)
        self.assertEqual([row["gp"] for row in bridged["rounds"]], list(OFFICIAL_GPS))
        self.assertEqual(
            [row["seed"] for row in bridged["rounds"]],
            [row["seed"] for row in self.manifest["rounds"]],
        )
        plans = build_season_plans_v117(bridged)
        self.assertEqual(len(plans), 18)
        self.assertEqual([plan.config.seed for plan in plans],
                         [row["seed"] for row in self.manifest["rounds"]])

    def test_preserves_matching_explicit_seeds(self):
        self.payload["rounds"][0]["seed"] = self.manifest["rounds"][0]["seed"]
        bridged = attach_round_seeds_v266(self.payload, self.manifest)
        self.assertEqual(bridged["rounds"][0]["seed"], self.payload["rounds"][0]["seed"])

    def test_rejects_conflicting_explicit_seed(self):
        self.payload["rounds"][0]["seed"] = -999
        with self.assertRaisesRegex(ValueError, "conflicts with manifest"):
            attach_round_seeds_v266(self.payload, self.manifest)

    def test_rejects_manifest_calendar_order_or_count_errors(self):
        wrong_order = copy.deepcopy(self.manifest)
        wrong_order["rounds"][0], wrong_order["rounds"][1] = wrong_order["rounds"][1], wrong_order["rounds"][0]
        with self.assertRaisesRegex(ValueError, "order mismatch"):
            attach_round_seeds_v266(self.payload, wrong_order)
        short = copy.deepcopy(self.manifest)
        short["rounds"].pop()
        with self.assertRaisesRegex(ValueError, "exactly 18"):
            attach_round_seeds_v266(self.payload, short)

    def test_rejects_invalid_seed_and_v117_calendar(self):
        invalid_seed = copy.deepcopy(self.manifest)
        invalid_seed["rounds"][0]["seed"] = True
        with self.assertRaisesRegex(ValueError, "must be an integer"):
            attach_round_seeds_v266(self.payload, invalid_seed)
        wrong_payload = copy.deepcopy(self.payload)
        wrong_payload["rounds"][0]["gp"] = "Monaco"
        with self.assertRaisesRegex(ValueError, "V117 round order mismatch"):
            attach_round_seeds_v266(wrong_payload, self.manifest)

    def test_does_not_mutate_inputs_or_invent_other_race_fields(self):
        before_payload = copy.deepcopy(self.payload)
        before_manifest = copy.deepcopy(self.manifest)
        bridged = attach_round_seeds_v266(self.payload, self.manifest)
        self.assertEqual(self.payload, before_payload)
        self.assertEqual(self.manifest, before_manifest)
        self.assertEqual(set(bridged["rounds"][0]), set(self.payload["rounds"][0]) | {"seed"})


if __name__ == "__main__":
    unittest.main(verbosity=2)
