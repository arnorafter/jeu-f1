import unittest

from V294.openf1_pit_lane_pool_v294 import (
    bind_openf1_pit_lane_pool_v294,
    fetch_openf1_pit_lane_transit_pool_v294,
)


class OpenF1PitLanePoolV294Tests(unittest.TestCase):
    def test_pools_only_normal_pit_lane_rows_with_stationary_time_available(self):
        seen = []
        def fetch(url):
            seen.append(url)
            if "/meetings?" in url:
                return [{"meeting_key": 1208, "circuit_short_name": "Yas Marina", "is_cancelled": False}]
            if "/sessions?" in url:
                return [{"session_key": 9662, "session_name": "Race", "meeting_key": 1208}]
            if "/pit?" in url:
                return [
                    {"lane_duration": 23.0, "stop_duration": 2.0},
                    {"lane_duration": 24.0, "stop_duration": 3.0},
                    {"lane_duration": 50.0, "stop_duration": 2.0},
                    {"lane_duration": 25.0, "stop_duration": None},
                    {"lane_duration": 20.0, "stop_duration": 12.0},
                ]
            raise AssertionError(url)
        result = fetch_openf1_pit_lane_transit_pool_v294(
            "Abu Dhabi", years=(2024,), fetch_json=fetch
        )
        self.assertEqual(result["pit_lane_loss_s"], 21.0)
        self.assertEqual(result["pit_lane_source"]["sample_count"], 2)
        self.assertEqual(result["pit_lane_source"]["race_sessions"][0]["sample_count"], 2)
        self.assertIn("not_net_loss_vs_on_track", result["pit_lane_source"]["semantics"])

    def test_skips_unavailable_year_and_uses_later_available_season(self):
        calls = []
        def fetch(url):
            calls.append(url)
            if "/meetings?year=2024" in url:
                return []
            if "/meetings?year=2025" in url:
                return [{"meeting_key": 1300, "circuit_short_name": "Yas Marina", "is_cancelled": False}]
            if "/sessions?" in url:
                return [{"session_key": 9777, "session_name": "Race", "meeting_key": 1300}]
            return [{"lane_duration": 23.0, "stop_duration": 2.0}]
        result = fetch_openf1_pit_lane_transit_pool_v294(
            "Abu Dhabi", years=(2024, 2025), fetch_json=fetch
        )
        self.assertEqual(result["pit_lane_loss_s"], 21.0)
        self.assertEqual(result["pit_lane_source"]["sample_count"], 1)
        self.assertEqual(result["pit_lane_source"]["skipped_years"][0]["year"], 2024)

    def test_skips_failed_pit_endpoint_and_uses_later_season(self):
        def fetch(url):
            if "/meetings?year=2024" in url:
                return [{"meeting_key": 1208, "circuit_short_name": "Yas Marina", "is_cancelled": False}]
            if "/meetings?year=2025" in url:
                return [{"meeting_key": 1300, "circuit_short_name": "Yas Marina", "is_cancelled": False}]
            if "/sessions?" in url:
                key = 1208 if "meeting_key=1208" in url else 1300
                return [{"session_key": key + 8000, "session_name": "Race", "meeting_key": key}]
            if "session_key=9208" in url:
                raise OSError("temporary network failure")
            return [{"lane_duration": 23.0, "stop_duration": 2.0}]
        result = fetch_openf1_pit_lane_transit_pool_v294(
            "Abu Dhabi", years=(2024, 2025), fetch_json=fetch
        )
        self.assertEqual(result["pit_lane_loss_s"], 21.0)
        self.assertEqual(result["pit_lane_source"]["sample_count"], 1)
        self.assertEqual(result["pit_lane_source"]["skipped_years"][0]["year"], 2024)
        self.assertIn("temporary network failure", result["pit_lane_source"]["skipped_years"][0]["reason"])

    def test_fails_closed_when_no_stop_duration_is_available(self):
        def fetch(url):
            if "/meetings?" in url:
                return [{"meeting_key": 1208, "circuit_short_name": "Yas Marina", "is_cancelled": False}]
            if "/sessions?" in url:
                return [{"session_key": 9662, "session_name": "Race", "meeting_key": 1208}]
            return [{"lane_duration": 23.0}, {"lane_duration": 24.0, "stop_duration": None}]
        with self.assertRaisesRegex(ValueError, "no normal pit observations"):
            fetch_openf1_pit_lane_transit_pool_v294(
                "Abu Dhabi", years=(2024,), fetch_json=fetch
            )

    def test_preserves_rounds_with_explicit_session_keys_for_v291(self):
        payload = {"openf1_auto_resolve": True, "rounds": [
            {"gp": "Abu Dhabi", "openf1_session_key": 9662},
        ]}
        calls = []
        def provider(gp, years):
            calls.append(gp)
            return {"pit_lane_loss_s": 20.0}
        result = bind_openf1_pit_lane_pool_v294(payload, pit_lane_provider=provider)
        self.assertEqual(calls, [])
        self.assertEqual(result["rounds"], payload["rounds"])

    def test_binds_only_missing_values_and_preserves_explicit_ones(self):
        payload = {"openf1_auto_resolve": True, "rounds": [
            {"gp": "Hockenheim"},
            {"gp": "Monza", "pit_lane_loss_s": 18.5},
            {"gp": "Imola"},
        ]}
        calls = []
        def provider(gp, years):
            calls.append((gp, years))
            if gp == "Hockenheim":
                raise ValueError("pre-2023 venue reference")
            return {"pit_lane_loss_s": 20.25, "pit_lane_source": {"provider": "test"}}
        result = bind_openf1_pit_lane_pool_v294(payload, pit_lane_provider=provider)
        self.assertEqual(calls, [
            ("Hockenheim", (2024, 2025, 2026)),
            ("Imola", (2024, 2025, 2026)),
        ])
        self.assertNotIn("pit_lane_loss_s", result["rounds"][0])
        self.assertEqual(result["rounds"][1]["pit_lane_loss_s"], 18.5)
        self.assertEqual(result["rounds"][2]["pit_lane_loss_s"], 20.25)
        self.assertEqual(result["openf1_source_errors"][0]["gp"], "Hockenheim")
        self.assertNotIn("pit_lane_loss_s", payload["rounds"][2])


if __name__ == "__main__":
    unittest.main(verbosity=2)
