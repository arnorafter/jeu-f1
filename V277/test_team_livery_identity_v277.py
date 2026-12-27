import json
import unittest
from pathlib import Path


class TeamLiveryIdentityV277Tests(unittest.TestCase):
    def test_exactly_six_official_teams_have_historical_livery_references(self):
        manifest = json.loads(
            (Path(__file__).with_name("team_livery_identity_v277.json")).read_text(encoding="utf-8")
        )
        teams = manifest["teams"]
        self.assertEqual(
            set(teams),
            {"Ferrari", "McLaren", "Mercedes", "Williams", "Benetton", "Red Bull"},
        )
        for team, identity in teams.items():
            with self.subTest(team=team):
                self.assertTrue(identity["reference"])
                self.assertRegex(identity["primary"], r"^#[0-9A-Fa-f]{6}$")
                self.assertRegex(identity["secondary"], r"^#[0-9A-Fa-f]{6}$")

    def test_senna_mansell_and_schumacher_references_are_historically_specific(self):
        manifest = json.loads(
            (Path(__file__).with_name("team_livery_identity_v277.json")).read_text(encoding="utf-8")
        )
        teams = manifest["teams"]
        self.assertIn("1992", teams["McLaren"]["reference"])
        self.assertIn("MP4/7A", teams["McLaren"]["reference"])
        self.assertIn("1992", teams["Williams"]["reference"])
        self.assertIn("FW14B", teams["Williams"]["reference"])
        self.assertIn("1994", teams["Benetton"]["reference"])
        self.assertIn("1995", teams["Benetton"]["reference"])


if __name__ == "__main__":
    unittest.main()
