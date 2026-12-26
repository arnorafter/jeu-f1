import unittest
from pathlib import Path
from V191.collect_missing_circuit_telemetry_v191 import TARGETS, find_order_changes, collect_all


class V191Tests(unittest.TestCase):
    def test_exactly_the_two_missing_2024_targets_are_in_supplement(self):
        self.assertEqual(set(TARGETS), {"Germany Hockenheim", "Germany Nürburgring"})
        self.assertEqual(TARGETS["Germany Hockenheim"]["year"], 2019)
        self.assertEqual(TARGETS["Germany Nürburgring"]["year"], 2020)

    def test_pairwise_order_change_is_detected_without_confirmation(self):
        rows = [
            {"Driver": "AAA", "LapNumber": 4, "Position": 5},
            {"Driver": "BBB", "LapNumber": 4, "Position": 6},
            {"Driver": "AAA", "LapNumber": 5, "Position": 7},
            {"Driver": "BBB", "LapNumber": 5, "Position": 6},
        ]
        found = find_order_changes(rows)
        self.assertEqual(len(found), 1)
        self.assertEqual(found[0]["lap_number"], 5)
        self.assertEqual(found[0]["status"], "UNCLASSIFIED_POSITION_ORDER_CHANGE_REQUIRES_PIT_AND_GEOMETRIC_REVIEW")

    def test_same_order_does_not_create_candidate(self):
        rows = [
            {"Driver": "AAA", "LapNumber": 1, "Position": 1},
            {"Driver": "BBB", "LapNumber": 1, "Position": 2},
            {"Driver": "AAA", "LapNumber": 2, "Position": 1},
            {"Driver": "BBB", "LapNumber": 2, "Position": 2},
        ]
        self.assertEqual(find_order_changes(rows), [])

    def test_candidate_limit_is_enforced(self):
        rows = []
        for lap in range(1, 5):
            rows.extend([
                {"Driver": "AAA", "LapNumber": lap, "Position": 1 if lap % 2 else 2},
                {"Driver": "BBB", "LapNumber": lap, "Position": 2 if lap % 2 else 1},
            ])
        self.assertEqual(len(find_order_changes(rows, 1)), 1)

    def test_invalid_limit_rejected(self):
        with self.assertRaises(ValueError):
            find_order_changes([], 0)

    def test_aggregate_keeps_both_targets(self):
        def fake(target, config, cache, limit):
            return {"target": target, "status": "COLLECTED", "candidate_count": 0}
        result = collect_all(Path("/tmp/unused"), collector=fake)
        self.assertEqual(result["target_count"], 2)
        self.assertEqual({x["target"] for x in result["circuits"]}, set(TARGETS))


if __name__ == "__main__":
    unittest.main()
