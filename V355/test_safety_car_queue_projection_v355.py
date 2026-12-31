import unittest
from types import SimpleNamespace

from f1_safety_car_control_v87 import SCPhase
from safety_car_queue_projection_v355 import project_safety_car_queue_v355


def snapshot(lap=12):
    # Deterministic 18-car field; deliberately shuffled to test source ordering.
    rows = []
    for i in reversed(range(18)):
        progress = 12.0 - i * 0.08
        rows.append(SimpleNamespace(
            lap=lap,
            car_id=f"CAR-{i:02d}",
            completed_laps=int(progress),
            progress_laps=progress,
            elapsed_s=1000.0 + i * 3.0,
        ))
    return rows


class V355SafetyCarQueueProjectionTests(unittest.TestCase):
    def test_projects_exactly_18_cars_into_v87_queue(self):
        result = project_safety_car_queue_v355(snapshot())
        self.assertEqual(result.source_lap, 12)
        self.assertEqual(result.frame.phase, SCPhase.QUEUED)
        self.assertEqual(result.frame.queued_count, 18)
        self.assertEqual(len(result.frame.ordered_car_ids), 18)
        self.assertEqual(len(set(result.frame.ordered_car_ids)), 18)

    def test_preserves_v91_progress_order(self):
        result = project_safety_car_queue_v355(snapshot())
        values = [progress for _, progress in result.ordered_progress_laps]
        self.assertEqual(values, sorted(values, reverse=True))

    def test_elapsed_time_breaks_equal_progress_ties(self):
        rows = snapshot()
        rows[0] = SimpleNamespace(**{**vars(rows[0]), "progress_laps": 11.0, "completed_laps": 11, "elapsed_s": 2000.0})
        rows[1] = SimpleNamespace(**{**vars(rows[1]), "progress_laps": 11.0, "completed_laps": 11, "elapsed_s": 1000.0})
        result = project_safety_car_queue_v355(rows)
        positions = {car_id: index for index, car_id in enumerate(result.frame.ordered_car_ids)}
        self.assertLess(positions[rows[1].car_id], positions[rows[0].car_id])

    def test_rejects_incomplete_or_duplicate_grid(self):
        with self.assertRaises(ValueError):
            project_safety_car_queue_v355(snapshot()[:-1])
        rows = snapshot()
        rows[-1] = SimpleNamespace(**{**vars(rows[-1]), "car_id": rows[0].car_id})
        with self.assertRaises(ValueError):
            project_safety_car_queue_v355(rows)

    def test_rejects_mixed_laps_and_non_finite_physics(self):
        rows = snapshot()
        rows[0] = SimpleNamespace(**{**vars(rows[0]), "lap": 11})
        with self.assertRaises(ValueError):
            project_safety_car_queue_v355(rows)
        rows = snapshot()
        rows[0] = SimpleNamespace(**{**vars(rows[0]), "elapsed_s": float("nan")})
        with self.assertRaises(ValueError):
            project_safety_car_queue_v355(rows)

    def test_projection_does_not_claim_physical_neutralisation(self):
        result = project_safety_car_queue_v355(snapshot())
        self.assertIn("logical only", result.note)
        self.assertIn("no physical", result.note)


if __name__ == "__main__":
    unittest.main(verbosity=2)
