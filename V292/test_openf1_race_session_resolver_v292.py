import unittest

from V292.openf1_race_session_resolver_v292 import resolve_openf1_race_session_v292


class OpenF1RaceSessionResolverV292Tests(unittest.TestCase):
    def test_resolves_exact_meeting_and_race_session(self):
        seen = []
        def fetch(url):
            seen.append(url)
            if "/meetings?" in url:
                return [
                    {"meeting_key": 1208, "circuit_short_name": "Yas Marina", "meeting_name": "Abu Dhabi Grand Prix", "is_cancelled": False},
                    {"meeting_key": 1209, "circuit_short_name": "Melbourne", "meeting_name": "Australian Grand Prix", "is_cancelled": False},
                ]
            return [
                {"session_key": 9662, "session_name": "Race", "date_start": "2024-12-08T13:00:00+00:00"},
                {"session_key": 9661, "session_name": "Qualifying"},
            ]
        result = resolve_openf1_race_session_v292("Abu Dhabi", reference_year=2024, fetch_json=fetch)
        self.assertEqual(result["meeting_key"], 1208)
        self.assertEqual(result["session_key"], 9662)
        self.assertEqual(seen, [
            "https://api.openf1.org/v1/meetings?year=2024",
            "https://api.openf1.org/v1/sessions?meeting_key=1208",
        ])

    def test_rejects_ambiguous_meetings(self):
        def fetch(url):
            return [
                {"meeting_key": 1, "circuit_short_name": "Barcelona", "is_cancelled": False},
                {"meeting_key": 2, "circuit_short_name": "Barcelona", "is_cancelled": False},
            ]
        with self.assertRaisesRegex(ValueError, "found 2"):
            resolve_openf1_race_session_v292("Espagne", reference_year=2024, fetch_json=fetch)

    def test_rejects_missing_race_session(self):
        def fetch(url):
            if "/meetings?" in url:
                return [{"meeting_key": 1208, "circuit_short_name": "Yas Marina", "is_cancelled": False}]
            return [{"session_key": 9661, "session_name": "Qualifying"}]
        with self.assertRaisesRegex(ValueError, "exactly one Race session"):
            resolve_openf1_race_session_v292("Abu Dhabi", reference_year=2024, fetch_json=fetch)

    def test_rejects_pre_2023_reference_year(self):
        with self.assertRaisesRegex(ValueError, "unavailable"):
            resolve_openf1_race_session_v292("Hockenheim", reference_year=2019, fetch_json=lambda _: [])

    def test_rejects_unknown_circuit(self):
        with self.assertRaisesRegex(ValueError, "no approved OpenF1 circuit alias"):
            resolve_openf1_race_session_v292("Unknown GP", reference_year=2024, fetch_json=lambda _: [])


if __name__ == "__main__":
    unittest.main(verbosity=2)
