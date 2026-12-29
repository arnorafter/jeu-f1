import unittest
from unittest.mock import patch

import f1_new_game_setup_v114 as setup


class V114NewGamePreflightTests(unittest.TestCase):
    def setUp(self):
        self.roster = tuple(
            {"driver": f"Driver {i:02d}", "team": setup.OFFICIAL_TEAMS[(i - 1) // 3]}
            for i in range(1, 19)
        )
        self.draft = {
            "schema_version": 1,
            "seasonName": "Saison test",
            "team": "Ferrari",
            "rounds": list(range(18)),
        }

    def test_valid_draft_uses_authoritative_roster_and_fails_closed(self):
        with patch.object(setup, "load_official_roster_v114", return_value=self.roster):
            result = setup.validate_new_game_draft_v114(self.draft)
        self.assertEqual(result["roster_count"], 18)
        self.assertEqual(result["team_count"], 6)
        self.assertEqual(result["circuit_geometry_count"], 18)
        self.assertEqual(result["circuit_geometry_status"], "V329_finally_accepted_for_gameplay")
        self.assertEqual(result["engine_driver_profiles_count"], 18)
        self.assertEqual(result["engine_circuit_profiles_count"], 18)
        self.assertEqual(result["grand_prix_order"], list(setup.OFFICIAL_GPS))
        self.assertEqual(result["selected_team"], "Ferrari")
        self.assertFalse(result["ready_for_simulation"])
        self.assertTrue(result["missing_engine_inputs"])

    def test_rejects_missing_calendar_round(self):
        bad = dict(self.draft, rounds=list(range(17)))
        with self.assertRaisesRegex(ValueError, "18-GP"):
            setup.validate_new_game_draft_v114(bad)

    def test_rejects_duplicate_or_invalid_calendar_index(self):
        bad = dict(self.draft, rounds=list(range(17)) + [16])
        with self.assertRaisesRegex(ValueError, "exactly once"):
            setup.validate_new_game_draft_v114(bad)
        bad = dict(self.draft, rounds=list(range(17)) + [18])
        with self.assertRaisesRegex(ValueError, "invalid"):
            setup.validate_new_game_draft_v114(bad)

    def test_rejects_unvalidated_team(self):
        bad = dict(self.draft, team="Force India")
        with self.assertRaisesRegex(ValueError, "six validated teams"):
            setup.validate_new_game_draft_v114(bad)

    def test_rejects_empty_or_oversized_season_name(self):
        with self.assertRaisesRegex(ValueError, "Season name"):
            setup.validate_new_game_draft_v114(dict(self.draft, seasonName=" "))
        with self.assertRaisesRegex(ValueError, "Season name"):
            setup.validate_new_game_draft_v114(dict(self.draft, seasonName="x" * 61))


if __name__ == "__main__":
    unittest.main()
