import unittest
from unittest.mock import patch

from V291.openf1_pit_lane_source_v291 import (
    bind_openf1_pit_lane_transit_v291,
    fetch_openf1_pit_lane_transit_v291,
)


class OpenF1PitLaneSourceV291Tests(unittest.TestCase):
    def test_subtracts_stationary_time_before_median(self):
        seen = []
        pits = [
            {"lane_duration": 23.0, "stop_duration": 2.0},
            {"lane_duration": 24.0, "stop_duration": 3.0},
            {"lane_duration": 25.0, "stop_duration": 4.0},
            {"lane_duration": 22.0, "stop_duration": None},
        ]

        def fetch(url):
            seen.append(url)
            if "/sessions?" in url:
                return [{"session_key": 9662, "session_name": "Race", "meeting_key": 1208}]
            return pits

        result = fetch_openf1_pit_lane_transit_v291(9662, fetch_json=fetch)
        self.assertEqual(seen, [
            "https://api.openf1.org/v1/sessions?session_key=9662",
            "https://api.openf1.org/v1/pit?session_key=9662",
        ])
        self.assertEqual(result["pit_lane_loss_s"], 21.0)
        self.assertEqual(result["pit_lane_source"]["sample_count"], 3)
        self.assertEqual(
            result["pit_lane_source"]["semantics"],
            "pit_lane_transit_excluding_stationary_tyre_change_not_net_loss_vs_on_track",
        )

    def test_auto_resolves_race_session_from_gp_and_reference_year(self):
        seen = []
        def fetch(url):
            seen.append(url)
            if "/meetings?" in url:
                return [{"meeting_key": 1208, "circuit_short_name": "Yas Marina", "is_cancelled": False}]
            if "/sessions?" in url:
                return [{"session_key": 9662, "session_name": "Race", "meeting_key": 1208}]
            return [
                {"lane_duration": 23.0, "stop_duration": 2.0},
                {"lane_duration": 24.0, "stop_duration": 3.0},
            ]
        result = fetch_openf1_pit_lane_transit_v291(gp="Abu Dhabi", reference_year=2024, fetch_json=fetch)
        self.assertEqual(result["pit_lane_loss_s"], 21.0)
        self.assertEqual(result["pit_lane_source"]["session_key"], "9662")
        self.assertEqual(seen, [
            "https://api.openf1.org/v1/meetings?year=2024",
            "https://api.openf1.org/v1/sessions?meeting_key=1208",
            "https://api.openf1.org/v1/pit?session_key=9662",
        ])

    def test_auto_resolution_skips_unsupported_gp_and_continues(self):
        payload = {"openf1_auto_resolve": True, "rounds": [
            {"gp": "Nürburgring"},
            {"gp": "Monza"},
        ]}
        def provider(*, gp, reference_year=None):
            if gp == "Nürburgring":
                raise ValueError("reference year 2020 is outside OpenF1 coverage")
            return {"pit_lane_loss_s": 19.5}
        with patch("V291.openf1_pit_lane_source_v291.fetch_openf1_pit_lane_transit_v291", side_effect=provider):
            result = bind_openf1_pit_lane_transit_v291(payload)
        self.assertNotIn("pit_lane_loss_s", result["rounds"][0])
        self.assertEqual(result["rounds"][1]["pit_lane_loss_s"], 19.5)
        self.assertEqual(result["openf1_source_errors"][0]["gp"], "Nürburgring")

    def test_rejects_non_race_sessions(self):
        def fetch(url):
            return [{"session_key": 9662, "session_name": "Qualifying"}]
        with self.assertRaisesRegex(ValueError, "Race session"):
            fetch_openf1_pit_lane_transit_v291(9662, fetch_json=fetch)

    def test_rejects_missing_stationary_duration(self):
        def fetch(url):
            if "/sessions?" in url:
                return [{"session_key": 9662, "session_name": "Race"}]
            return [{"lane_duration": 22.0}, {"lane_duration": 24.0, "stop_duration": None}]
        with self.assertRaisesRegex(ValueError, "both lane_duration and stop_duration"):
            fetch_openf1_pit_lane_transit_v291(9662, fetch_json=fetch)

    def test_rejects_invalid_transit_duration(self):
        def fetch(url):
            if "/sessions?" in url:
                return [{"session_key": 9662, "session_name": "Race"}]
            return [{"lane_duration": 2.0, "stop_duration": 3.0}]
        with self.assertRaisesRegex(ValueError, "both lane_duration and stop_duration"):
            fetch_openf1_pit_lane_transit_v291(9662, fetch_json=fetch)

    def test_binds_only_missing_field_and_preserves_explicit_value(self):
        calls = []
        payload = {"rounds": [
            {"gp": "Abu Dhabi", "openf1_session_key": 9662},
            {"gp": "Mexico", "openf1_session_key": 9625, "pit_lane_loss_s": 18.5},
            {"gp": "Canada"},
        ]}

        def provider(key):
            calls.append(key)
            return {
                "pit_lane_loss_s": 20.25,
                "pit_lane_source": {"provider": "test", "session_key": str(key)},
            }

        result = bind_openf1_pit_lane_transit_v291(payload, pit_lane_provider=provider)
        self.assertEqual(calls, [9662])
        self.assertEqual(result["rounds"][0]["pit_lane_loss_s"], 20.25)
        self.assertEqual(result["rounds"][1]["pit_lane_loss_s"], 18.5)
        self.assertNotIn("pit_lane_loss_s", result["rounds"][2])
        self.assertNotIn("pit_lane_loss_s", payload["rounds"][0])


if __name__ == "__main__":
    unittest.main(verbosity=2)
