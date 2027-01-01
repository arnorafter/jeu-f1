import unittest
from types import SimpleNamespace

from V466.explicit_lateral_handoff_v466 import forward_explicit_lateral_snapshot_v466

CAR_IDS = tuple(f"CAR-{i:02d}" for i in range(1, 19))


class FakeIngress:
    def __init__(self):
        self.car_ids = CAR_IDS
        self.snapshots = []
        self.resolved = 0

    def record_snapshot(self, snapshot):
        self.snapshots.append(snapshot)

    def resolve_and_publish(self, *, race_laps):
        self.resolved += 1
        return {"duels_resolved": 1, "signals_validated": 1, "race_laps": race_laps}


def frame(lateral=True):
    return [{
        "car_id": car, "lap": 1, "distance_m": 1000.0 + i,
        "speed_kmh": 180.0, "lateral_error_m": 0.2,
        **({"lateral_offset_m": (-1.0 if i % 2 else 1.0)} if lateral else {}),
    } for i, car in enumerate(CAR_IDS)]


class V466ExplicitLateralHandoffTests(unittest.TestCase):
    def test_missing_lateral_offsets_fail_closed_without_recording(self):
        ingress = FakeIngress()
        result = forward_explicit_lateral_snapshot_v466(ingress, 1.0, frame(False), race_laps=60)
        self.assertFalse(result["forwarded"])
        self.assertEqual(result["reason"], "LATERAL_OFFSETS_UNAVAILABLE")
        self.assertEqual(ingress.snapshots, [])
        self.assertEqual(ingress.resolved, 0)

    def test_complete_explicit_lateral_frame_reaches_existing_v464_resolver(self):
        ingress = FakeIngress()
        result = forward_explicit_lateral_snapshot_v466(ingress, 1.0, frame(), race_laps=60)
        self.assertTrue(result["forwarded"])
        self.assertEqual(result["duels_resolved"], 1)
        self.assertEqual(len(ingress.snapshots), 1)
        self.assertEqual(len(ingress.snapshots[0].cars), 18)
        self.assertEqual(ingress.snapshots[0].cars[0].lateral_offset_m, 1.0)

    def test_incomplete_or_wrong_grid_is_not_forwarded(self):
        ingress = FakeIngress()
        self.assertEqual(
            forward_explicit_lateral_snapshot_v466(ingress, 1.0, frame()[:-1], race_laps=60)["reason"],
            "INCOMPLETE_18_CAR_FRAME",
        )
        wrong = frame()
        wrong[0] = {**wrong[0], "car_id": "UNKNOWN"}
        self.assertEqual(
            forward_explicit_lateral_snapshot_v466(ingress, 1.0, wrong, race_laps=60)["reason"],
            "CAR_GRID_MISMATCH",
        )
        self.assertEqual(ingress.snapshots, [])

    def test_non_finite_offset_is_rejected(self):
        ingress = FakeIngress()
        bad = frame()
        bad[0]["lateral_offset_m"] = float("nan")
        with self.assertRaisesRegex(ValueError, "finite"):
            forward_explicit_lateral_snapshot_v466(ingress, 1.0, bad, race_laps=60)


if __name__ == "__main__":
    unittest.main()
