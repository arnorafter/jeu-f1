import unittest

import numpy as np

from V194.compare_event_relative_progress_v194 import (
    align_and_project,
    compare_event_progress,
)


class V194Tests(unittest.TestCase):
    def test_alignment_projects_recorded_points_to_track_progress(self):
        theta = np.linspace(0, 2 * np.pi, 500, endpoint=False)
        centerline = np.column_stack((
            450 * np.cos(theta) + 30 * np.sin(2 * theta),
            280 * np.sin(theta) + 12 * np.cos(3 * theta),
        ))
        indices = np.linspace(0, 499, 240, dtype=int)
        target = centerline[indices]
        angle = 0.42
        rotation = np.array([
            [np.cos(angle), -np.sin(angle)],
            [np.sin(angle), np.cos(angle)],
        ])
        translation = np.array([900.0, -600.0])
        gps_m = (target - translation) @ rotation.T
        result = align_and_project(gps_m / 0.1, centerline)
        self.assertEqual(len(result["progress_m"]), len(target))
        self.assertAlmostEqual(result["track_length_m"], np.linalg.norm(np.diff(centerline, axis=0), axis=1).sum() + np.linalg.norm(centerline[-1] - centerline[0]), places=3)
        self.assertGreater(result["direction_consistency_pct"], 95.0)

    def test_event_comparison_is_diagnostic_and_never_confirms_pass(self):
        theta = np.linspace(0, 2 * np.pi, 240, endpoint=False)
        points = np.column_stack((400 * np.cos(theta), 250 * np.sin(theta))).tolist()
        samples_a, samples_b = [], []
        for i, index in enumerate(np.linspace(0, 239, 120, dtype=int)):
            x, y = points[index]
            samples_a.append({"date": f"2024-01-01T00:{i // 60:02d}:{i % 60:02d}+00:00", "x": x * 10, "y": y * 10})
            j = (index - 4) % 240
            xb, yb = points[j]
            samples_b.append({"date": f"2024-01-01T00:{i // 60:02d}:{i % 60:02d}+00:00", "x": xb * 10, "y": yb * 10})
        lap_a = {"driver_number": 4, "lap_number": 2, "lap_duration_s": 90.0, "event_offset_from_lap_start_s": 20.0}
        lap_b = {"driver_number": 14, "lap_number": 2, "lap_duration_s": 90.0, "event_offset_from_lap_start_s": 20.0}
        event = {
            "status": "FULL_LAP_SAMPLES_COLLECTED",
            "candidate": {
                "session_key": 100, "date": "2024-01-01T00:00:20+00:00",
                "overtaking_driver_number": 4, "overtaken_driver_number": 14, "position": 6,
            },
            "driver_laps": {"4": lap_a, "14": lap_b},
            "location_samples_by_driver": {"4": samples_a, "14": samples_b},
            "position_samples_by_driver": {"4": [], "14": []},
        }
        v192 = {"circuits": [{"target": "Abu Dhabi", "status": "COLLECTED", "events": [event]}]}
        geometry = {"source": "fixture", "tracks": [{
            "circuit": "Abu Dhabi", "points": points,
        }]}
        result = compare_event_progress(v192, geometry)
        row = result["events"][0]
        self.assertEqual(row["status"], "LONGITUDINAL_POSITION_DIAGNOSTIC_ONLY")
        self.assertFalse(row["pass_confirmed"])
        self.assertFalse(row["lateral_position_available"])
        self.assertEqual(result["summary"]["candidate_events"], 1)

    def test_missing_geometry_and_unmatched_events_remain_visible(self):
        v192 = {"circuits": [
            {"target": "Bahrain", "status": "COLLECTED", "events": [{
                "candidate": {"session_key": 1, "date": "2024-01-01T00:00:00+00:00",
                              "overtaking_driver_number": 1, "overtaken_driver_number": 2},
                "status": "FULL_LAP_SAMPLES_COLLECTED",
            }]},
            {"target": "Japan", "status": "COLLECTED", "events": [{
                "candidate": {"session_key": 2, "date": "2024-01-01T00:00:00+00:00",
                              "overtaking_driver_number": 1, "overtaken_driver_number": 2},
                "status": "NO_LAP_MATCH_FOR_EVENT_TIMESTAMP",
            }]},
        ]}
        geometry = {"tracks": [{"circuit": "Japon", "points": np.column_stack((
            500 * np.cos(np.linspace(0, 2*np.pi, 120, endpoint=False)),
            300 * np.sin(np.linspace(0, 2*np.pi, 120, endpoint=False)),
        )).tolist()}]}
        result = compare_event_progress(v192, geometry)
        self.assertEqual(result["events"][0]["status"], "NO_CENTERLINE_IN_V141")
        self.assertEqual(result["events"][1]["status"], "NO_LAP_MATCH_FOR_EVENT_TIMESTAMP")


if __name__ == "__main__":
    unittest.main()
