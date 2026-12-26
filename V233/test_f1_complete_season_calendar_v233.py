import sys
import types
import unittest
from unittest.mock import patch

from V114.f1_new_game_setup_v114 import OFFICIAL_GPS
from V233.f1_complete_season_calendar_v233 import (
    run_complete_season_v233,
    validate_complete_calendar_v233,
)


class CompleteSeasonCalendarV233Tests(unittest.TestCase):
    def setUp(self):
        self.plans = tuple(types.SimpleNamespace(gp=gp) for gp in OFFICIAL_GPS)

    def test_accepts_all_18_circuits_in_approved_order(self):
        self.assertEqual(validate_complete_calendar_v233(self.plans), self.plans)

    def test_rejects_missing_circuit(self):
        with self.assertRaisesRegex(ValueError, "all 18"):
            validate_complete_calendar_v233(self.plans[:-1])

    def test_rejects_duplicate_circuit(self):
        plans = self.plans[:-1] + (self.plans[0],)
        with self.assertRaisesRegex(ValueError, "duplicates"):
            validate_complete_calendar_v233(plans)

    def test_rejects_reordered_calendar(self):
        plans = (self.plans[1], self.plans[0], *self.plans[2:])
        with self.assertRaisesRegex(ValueError, "calendar order"):
            validate_complete_calendar_v233(plans)

    def test_delegates_to_existing_season_engine_without_changing_rules(self):
        sentinel = object()
        fake_v97 = types.ModuleType("V97.f1_season_runner_v97")
        fake_v97.run_season_v97 = lambda plans: sentinel
        fake_package = types.ModuleType("V97")
        fake_package.__path__ = []
        with patch.dict(sys.modules, {
            "V97": fake_package,
            "V97.f1_season_runner_v97": fake_v97,
        }):
            result = run_complete_season_v233(self.plans)
        self.assertIs(result, sentinel)

if __name__ == "__main__":
    unittest.main(verbosity=2)
