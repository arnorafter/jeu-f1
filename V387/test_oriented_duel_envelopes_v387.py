import unittest

from V377.lateral_motion_v377 import LateralMotionRunV377, LateralMotionSampleV377
from V387.oriented_duel_envelopes_v387 import audit_oriented_duel_envelopes_v387


IDS = tuple(f"C{i:02d}" for i in range(18))


def make_run(attacker, defender):
    times = (0.0, 1.0, 2.0)
    streams = {}
    for cid in IDS:
        if cid == "C00":
            positions = attacker
        elif cid == "C01":
            positions = defender
        else:
            positions = tuple((500.0 + int(cid[1:]) * 20.0 + t * 10.0, 20.0)
                              for t in times)
        streams[cid] = tuple(
            LateralMotionSampleV377(t, x, 180.0, y)
            for t, (x, y) in zip(times, positions)
        )
    return LateralMotionRunV377(5000.0, streams)


class OrientedDuelEnvelopeV387Tests(unittest.TestCase):
    def audit(self, run):
        return audit_oriented_duel_envelopes_v387(
            run, attacker_id="C00", defender_id="C01",
            vehicle_length_m_by_car={cid: 5.0 for cid in IDS},
            vehicle_width_m_by_car={cid: 2.0 for cid in IDS},
        )

    def test_parallel_side_by_side_cars_are_clear(self):
        run = make_run(
            ((100, -1.2), (110, -1.2), (120, -1.2)),
            ((100, 1.2), (110, 1.2), (120, 1.2)),
        )
        self.assertEqual(self.audit(run).overlaps, ())

    def test_same_centre_positions_are_reported_as_overlap(self):
        run = make_run(
            ((100, 0), (110, 0), (120, 0)),
            ((100, 0), (110, 0), (120, 0)),
        )
        result = self.audit(run)
        self.assertEqual(result.checked_timestamps, 3)
        self.assertEqual(len(result.overlaps), 3)
        self.assertTrue(all(item.minimum_separation_margin_m < 0 for item in result.overlaps))

    def test_only_the_requested_duel_is_examined(self):
        run = make_run(
            ((100, -1.2), (110, -1.2), (120, -1.2)),
            ((100, 1.2), (110, 1.2), (120, 1.2)),
        )
        result = self.audit(run)
        self.assertEqual((result.attacker_id, result.defender_id), ("C00", "C01"))

    def test_rejects_degenerate_heading_instead_of_assuming_straight_ahead(self):
        run = make_run(
            ((100, 0), (100, 0), (100, 0)),
            ((110, 2), (110, 2), (110, 2)),
        )
        with self.assertRaisesRegex(ValueError, "degenerate position interval"):
            self.audit(run)

    def test_rejects_non_finite_timestamps(self):
        run = make_run(
            ((100, -1.2), (110, -1.2), (120, -1.2)),
            ((100, 1.2), (110, 1.2), (120, 1.2)),
        )
        streams = dict(run.samples_by_car)
        rows = list(streams["C00"])
        rows[1] = LateralMotionSampleV377(float("nan"), 110.0, 180.0, -1.2)
        streams["C00"] = tuple(rows)
        invalid = LateralMotionRunV377(run.circuit_length_m, streams)
        with self.assertRaisesRegex(ValueError, "timestamps must be finite"):
            self.audit(invalid)

    def test_rejects_missing_vehicle_dimensions(self):
        run = make_run(
            ((100, -1.2), (110, -1.2), (120, -1.2)),
            ((100, 1.2), (110, 1.2), (120, 1.2)),
        )
        with self.assertRaises(ValueError):
            audit_oriented_duel_envelopes_v387(
                run, attacker_id="C00", defender_id="C01",
                vehicle_length_m_by_car={cid: 5.0 for cid in IDS[:-1]},
                vehicle_width_m_by_car={cid: 2.0 for cid in IDS},
            )


if __name__ == "__main__":
    unittest.main()
