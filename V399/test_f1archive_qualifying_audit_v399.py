import unittest
from unittest.mock import patch

from V399.f1archive_qualifying_audit_v399 import (
    F1ArchiveClient, SessionSpec, _is_dry_lap, select_six_clean_laps,
    _position_points,
)


class TestF1ArchiveQualifyingAuditV399(unittest.TestCase):
    def setUp(self):
        self.weather = [
            {"ts_ns": 0, "rainfall": False},
            {"ts_ns": 100_000_000_000, "rainfall": False},
            {"ts_ns": 200_000_000_000, "rainfall": False},
        ]

    def lap(self, driver, lap_no, time_ns, start=30_000_000_000, end=90_000_000_000):
        return {"driver": driver, "lap": lap_no, "lap_time_ns": time_ns,
                "s1_ns": 20_000_000_000, "s2_ns": 20_000_000_000,
                "s3_ns": 20_000_000_000, "start_ns": start, "end_ns": end,
                "pit_in_ns": None, "pit_out_ns": None, "deleted": False}

    def test_selects_six_fastest_distinct_drivers(self):
        laps = [self.lap(i, 1, (100 + i) * 1_000_000_000) for i in range(1, 8)]
        selected = select_six_clean_laps(laps, self.weather)
        self.assertEqual(len(selected), 6)
        self.assertEqual([x["driver"] for x in selected], [1, 2, 3, 4, 5, 6])

    def test_excludes_pit_laps_deleted_laps_and_wet_weather(self):
        laps = [self.lap(i, 1, (100 + i) * 1_000_000_000) for i in range(1, 7)]
        laps[0]["pit_out_ns"] = 1
        laps[1]["deleted"] = True
        wet = [dict(x) for x in self.weather]
        wet[1]["rainfall"] = True
        self.assertFalse(_is_dry_lap(laps[2], wet))
        with self.assertRaises(ValueError):
            select_six_clean_laps(laps, wet)

    def test_unknown_weather_is_not_assumed_dry(self):
        weather = [{"ts_ns": x["ts_ns"], "rainfall": None} for x in self.weather]
        self.assertFalse(_is_dry_lap(self.lap(1, 1, 1_000_000_000), weather))

    def test_position_points_require_aligned_channels_and_100_samples(self):
        with self.assertRaises(ValueError):
            _position_points({"x": [1, 2], "y": [1]})
        with self.assertRaises(ValueError):
            _position_points({"x": [1] * 99, "y": [2] * 99})
        points = _position_points({"x": list(range(100)), "y": list(range(100))})
        self.assertEqual(points.shape, (100, 2))

    def test_api_client_uses_read_only_get_and_user_agent(self):
        class Response:
            status = 200
            def __enter__(self): return self
            def __exit__(self, *args): return False
            def read(self): return b'{"ok":true}'
        captured = {}
        def opener(request, timeout):
            captured["method"] = request.get_method()
            captured["agent"] = request.get_header("User-agent")
            return Response()
        client = F1ArchiveClient(opener=opener, sleep=lambda _: None)
        self.assertEqual(client.get_json("/test"), {"ok": True})
        self.assertEqual(captured["method"], "GET")
        self.assertIn("read-only", captured["agent"])

    def test_four_blocked_circuit_sessions_are_configured(self):
        from V399.f1archive_qualifying_audit_v399 import SESSIONS
        self.assertEqual({s.circuit for s in SESSIONS},
                         {"Abu Dhabi", "Zandvoort", "Hockenheim", "Nürburgring"})


if __name__ == "__main__":
    unittest.main(verbosity=2)
