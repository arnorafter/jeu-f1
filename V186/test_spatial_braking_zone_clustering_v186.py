import unittest

from V186.analyze_braking_mastery_spatial_repeated_laps import cluster_events


class SpatialBrakingClusterTests(unittest.TestCase):
    def test_one_event_per_lap_in_each_zone(self):
        events = [
            {"lap_number": 1, "progress": 0.200, "onset_speed_kmh": 180},
            {"lap_number": 1, "progress": 0.205, "onset_speed_kmh": 175},
            {"lap_number": 2, "progress": 0.201, "onset_speed_kmh": 179},
            {"lap_number": 3, "progress": 0.202, "onset_speed_kmh": 178},
            {"lap_number": 4, "progress": 0.203, "onset_speed_kmh": 177},
        ]

        clusters = cluster_events(events)

        self.assertEqual(len(clusters), 2)
        repeated_zone = max(clusters, key=len)
        self.assertEqual(len(repeated_zone), 4)
        self.assertEqual(
            len({event["lap_number"] for event in repeated_zone}),
            len(repeated_zone),
        )
        self.assertEqual(sorted(event["lap_number"] for event in repeated_zone), [1, 2, 3, 4])

    def test_same_lap_events_cannot_create_three_lap_repeatability(self):
        events = [
            {"lap_number": 7, "progress": 0.300},
            {"lap_number": 7, "progress": 0.301},
            {"lap_number": 7, "progress": 0.302},
        ]

        clusters = cluster_events(events)

        self.assertTrue(all(len({event["lap_number"] for event in c}) == len(c) for c in clusters))
        self.assertFalse(any(len({event["lap_number"] for event in c}) >= 3 for c in clusters))


if __name__ == "__main__":
    unittest.main()
