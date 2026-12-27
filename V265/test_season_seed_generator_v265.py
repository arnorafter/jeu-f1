import unittest

from V114.f1_new_game_setup_v114 import OFFICIAL_GPS
from V265.season_seed_generator_v265 import build_season_seeds_v265


class SeasonSeedGeneratorV265Tests(unittest.TestCase):
    def test_generates_one_seed_for_each_of_the_18_official_grands_prix(self):
        result = build_season_seeds_v265("Saison 2027")
        self.assertEqual(result["grand_prix_count"], 18)
        self.assertEqual([row["gp"] for row in result["seeds"]], list(OFFICIAL_GPS))
        self.assertEqual(len({row["seed"] for row in result["seeds"]}), 18)
        self.assertTrue(all(0 <= row["seed"] < 2**63 for row in result["seeds"]))
        self.assertFalse(result["simulation_started"])

    def test_same_identity_produces_identical_seeds(self):
        self.assertEqual(build_season_seeds_v265("Saison 2027"), build_season_seeds_v265("Saison 2027"))

    def test_different_identity_changes_generated_seeds(self):
        a = build_season_seeds_v265("Saison 2027")
        b = build_season_seeds_v265("Saison 2028")
        self.assertNotEqual([x["seed"] for x in a["seeds"]], [x["seed"] for x in b["seeds"]])

    def test_explicit_seed_is_preserved_without_changing_other_rounds(self):
        explicit = {OFFICIAL_GPS[0]: 123456}
        result = build_season_seeds_v265("Saison 2027", explicit)
        self.assertEqual(result["seeds"][0]["seed"], 123456)
        self.assertEqual(result["seeds"][0]["source"], "explicit_preserved")
        self.assertTrue(all(row["source"] == "deterministic_generated" for row in result["seeds"][1:]))

    def test_rejects_invalid_identity_and_unknown_rounds(self):
        for value in ("", "   ", "x" * 121, None, 2027):
            with self.assertRaises(ValueError):
                build_season_seeds_v265(value)
        with self.assertRaises(ValueError):
            build_season_seeds_v265("Saison 2027", {"Monaco": 1})

    def test_rejects_invalid_explicit_seed_values(self):
        for value in (True, -1, 2**63, 1.5, "12"):
            with self.assertRaises(ValueError):
                build_season_seeds_v265("Saison 2027", {OFFICIAL_GPS[0]: value})


if __name__ == "__main__":
    unittest.main(verbosity=2)
