import unittest

import numpy as np

from V193.audit_full_lap_centerline_v193 import (
    audit_full_lap_geometry,
    rigid_icp_diagnostics,
)


class V193Tests(unittest.TestCase):
    def test_rigid_icp_recovers_rotated_translated_metric_lap(self):
        theta = np.linspace(0, 2 * np.pi, 600, endpoint=False)
        centerline = np.column_stack((
            500 * np.cos(theta) + 35 * np.sin(2 * theta),
            310 * np.sin(theta) + 18 * np.cos(3 * theta),
        ))
        indices = np.linspace(0, 599, 280, dtype=int)
        target = centerline[indices]
        angle = 0.73
        rotation = np.array([
            [np.cos(angle), -np.sin(angle)],
            [np.sin(angle), np.cos(angle)],
        ])
        translation = np.array([1250.0, -840.0])
        gps_m = (target - translation) @ rotation.T
        gps_raw = gps_m / 0.1
        result = rigid_icp_diagnostics(gps_raw * 0.1, centerline)
        self.assertLess(result["alignment_rmse_m"], 5.0)
        self.assertGreater(result["direction_consistency_pct"], 95.0)
        self.assertGreater(result["signed_lap_progress_estimate"], 0.8)

    def test_missing_centerline_is_explicit_and_circuit_is_retained(self):
        v192 = {
            "circuits": [
                {"target": "Bahrain", "status": "COLLECTED", "events": []},
                {"target": "Germany Hockenheim", "status": "NO_RACE_SESSION_IN_V190_SOURCE", "events": []},
            ]
        }
        geometry = {"source": "test", "tracks": []}
        result = audit_full_lap_geometry(v192, geometry)
        self.assertEqual(len(result["circuits"]), 2)
        self.assertEqual(
            [row["status"] for row in result["circuits"]],
            ["NO_CENTERLINE_IN_V141", "NO_CENTERLINE_IN_V141"],
        )

    def test_duplicate_event_references_share_one_driver_lap(self):
        theta = np.linspace(0, 2 * np.pi, 240, endpoint=False)
        points = np.column_stack((400 * np.cos(theta), 250 * np.sin(theta))).tolist()
        samples = [
            {"date": f"2024-01-01T00:{i // 60:02d}:{i % 60:02d}+00:00", "x": float(x * 10), "y": float(y * 10)}
            for i, (x, y) in enumerate(np.asarray(points)[np.linspace(0, len(points) - 1, 120, dtype=int)])
        ]
        lap = {"driver_number": 4, "lap_number": 2, "lap_duration_s": 90.0}
        event = {
            "status": "FULL_LAP_SAMPLES_COLLECTED",
            "candidate": {
                "session_key": 100, "date": "2024-01-01T00:00:20+00:00",
                "overtaking_driver_number": 4, "overtaken_driver_number": 14,
            },
            "driver_laps": {"4": lap, "14": {**lap, "driver_number": 14}},
            "location_samples_by_driver": {"4": samples, "14": samples},
            "position_samples_by_driver": {"4": [], "14": []},
        }
        v192 = {"circuits": [{"target": "Abu Dhabi", "status": "COLLECTED", "events": [event, event]}]}
        geometry = {
            "source": "fixture",
            "tracks": [{
                "circuit": "Abu Dhabi", "point_count": len(points), "points": points,
            }],
        }
        result = audit_full_lap_geometry(v192, geometry)
        self.assertEqual(result["summary"]["unique_driver_laps"], 2)
        self.assertEqual(len(result["driver_laps"][0]["event_refs"]), 2)
        self.assertTrue(result["driver_laps"][0]["gps_timestamps_ordered"])


if __name__ == "__main__":
    unittest.main()
