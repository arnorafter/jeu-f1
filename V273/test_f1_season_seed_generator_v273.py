import unittest

from V114.f1_new_game_setup_v114 import OFFICIAL_GPS
from V273.f1_season_seed_generator_v273 import generate_season_seeds_v273


class SeasonSeedGeneratorV273Tests(unittest.TestCase):
    def test_generates_stable_seed_for_each_official_gp(self):
        payload = {"schema_version": 1, "season_name": "Saison 2027"}
        first = generate_season_seeds_v273(payload)
        second = generate_season_seeds_v273(payload)
        self.assertEqual([row["gp"] for row in first["seeds"]], list(OFFICIAL_GPS))
        self.assertEqual(first, second)
        self.assertEqual(first["grand_prix_count"], 18)
        self.assertTrue(all(type(row["seed"]) is int for row in first["seeds"]))
        self.assertTrue(all(row["source"] == "generated_deterministically" for row in first["seeds"]))
        self.assertFalse(first["sporting_parameters_changed"])

    def test_different_season_names_produce_distinct_seed_sets(self):
        a = generate_season_seeds_v273({"schema_version": 1, "season_name": "2027"})
        b = generate_season_seeds_v273({"schema_version": 1, "season_name": "2028"})
        self.assertNotEqual([x["seed"] for x in a["seeds"]], [x["seed"] for x in b["seeds"]])

    def test_preserves_explicit_seed_without_replacing_other_generated_seeds(self):
        gp = OFFICIAL_GPS[3]
        result = generate_season_seeds_v273({
            "schema_version": 1, "season_name": "2027", "seeds": {gp: 123456789},
        })
        selected = next(row for row in result["seeds"] if row["gp"] == gp)
        self.assertEqual(selected, {"gp": gp, "seed": 123456789, "source": "explicit"})
        self.assertEqual(sum(row["source"] == "explicit" for row in result["seeds"]), 1)
        self.assertEqual(sum(row["source"] == "generated_deterministically" for row in result["seeds"]), 17)

    def test_rejects_invalid_season_and_seed_payloads(self):
        invalid = [
            {},
            {"schema_version": 1, "season_name": " "},
            {"schema_version": 1, "season_name": "x" * 121},
            {"schema_version": 1, "season_name": "2027", "seeds": []},
            {"schema_version": 1, "season_name": "2027", "seeds": {"Unknown GP": 1}},
            {"schema_version": 1, "season_name": "2027", "seeds": {OFFICIAL_GPS[0]: True}},
        ]
        for payload in invalid:
            with self.subTest(payload=payload), self.assertRaises(ValueError):
                generate_season_seeds_v273(payload)


if __name__ == "__main__":
    unittest.main()
