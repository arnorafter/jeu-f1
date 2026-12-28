"""V292 official-calendar coverage and historical boundary regression tests."""
import unittest

from V114.f1_new_game_setup_v114 import OFFICIAL_GPS
from V292.openf1_race_session_resolver_v292 import (
    _CIRCUIT_ALIASES,
    _normalise,
    resolve_openf1_race_session_v292,
)


class OpenF1OfficialCalendarCoverageV292Tests(unittest.TestCase):
    def test_alias_registry_covers_exactly_the_validated_18_grand_prix(self):
        self.assertEqual(set(_CIRCUIT_ALIASES), set(OFFICIAL_GPS))
        self.assertEqual(len(_CIRCUIT_ALIASES), 18)
        for gp in OFFICIAL_GPS:
            aliases = _CIRCUIT_ALIASES[gp]
            self.assertTrue(aliases, gp)
            self.assertEqual(len(aliases), len(set(aliases)), gp)
            self.assertTrue(all(_normalise(alias) for alias in aliases), gp)

    def test_aliases_are_unambiguous_between_official_grands_prix(self):
        owners = {}
        for gp, aliases in _CIRCUIT_ALIASES.items():
            for alias in aliases:
                key = _normalise(alias)
                owners.setdefault(key, set()).add(gp)
        collisions = {alias: gps for alias, gps in owners.items() if len(gps) > 1}
        self.assertEqual(collisions, {})

    def test_historical_german_rounds_fail_closed_before_network_lookup(self):
        calls = []
        def fetch(url):
            calls.append(url)
            raise AssertionError("Unsupported historical year must not call OpenF1")
        for gp, year in (("Hockenheim", 2019), ("Nürburgring", 2020)):
            with self.subTest(gp=gp):
                with self.assertRaisesRegex(ValueError, "unavailable"):
                    resolve_openf1_race_session_v292(
                        gp, reference_year=year, fetch_json=fetch
                    )
        self.assertEqual(calls, [])

    def test_official_calendar_order_and_german_circuits_remain_intact(self):
        self.assertEqual(len(OFFICIAL_GPS), 18)
        self.assertIn("Hockenheim", OFFICIAL_GPS)
        self.assertIn("Nürburgring", OFFICIAL_GPS)
        self.assertEqual(len(set(OFFICIAL_GPS)), 18)


if __name__ == "__main__":
    unittest.main(verbosity=2)
