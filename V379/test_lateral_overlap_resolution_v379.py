"""Tests for bounded V379 lateral overlap resolution."""
import unittest

from V377.lateral_motion_v377 import LateralMotionRunV377, LateralMotionSampleV377
from V378.vehicle_envelope_overlap_v378 import audit_vehicle_envelope_overlaps_v378
from V379.lateral_overlap_resolution_v379 import resolve_lateral_overlaps_v379


def make_run():
    samples = {}
    for i in range(18):
        cid = f"C{i:02d}"
        distance = 100.0 if i < 2 else 300.0 + i * 100.0
        lateral = 0.0 if i < 2 else 10.0 + i
        samples[cid] = (
            LateralMotionSampleV377(0.0, distance, 100.0, lateral),
            LateralMotionSampleV377(0.5, distance + 2.0, 100.0, lateral),
        )
    return LateralMotionRunV377(10000.0, samples)


class V379Tests(unittest.TestCase):
    def inputs(self, budget=2.0):
        ids = {f"C{i:02d}" for i in range(18)}
        lengths = {cid: 4.0 for cid in ids}
        widths = {cid: 2.0 for cid in ids}
        budgets = {cid: budget for cid in ids}
        return lengths, widths, budgets

    def test_resolves_overlap_within_explicit_budgets(self):
        run = make_run()
        lengths, widths, budgets = self.inputs()
        result = resolve_lateral_overlaps_v379(
            run, vehicle_length_m_by_car=lengths, vehicle_width_m_by_car=widths,
            max_lateral_adjustment_m_by_car=budgets,
        )
        self.assertEqual(result.unresolved_conflicts, ())
        self.assertGreater(result.adjusted_samples, 0)
        audit = audit_vehicle_envelope_overlaps_v378(
            result.run, vehicle_length_m_by_car=lengths, vehicle_width_m_by_car=widths
        )
        self.assertEqual(audit.overlaps, ())

    def test_reports_conflict_when_budget_is_zero(self):
        lengths, widths, budgets = self.inputs(0.0)
        result = resolve_lateral_overlaps_v379(
            make_run(), vehicle_length_m_by_car=lengths, vehicle_width_m_by_car=widths,
            max_lateral_adjustment_m_by_car=budgets,
        )
        self.assertEqual(len(result.unresolved_conflicts), 2)

    def test_respects_explicit_bounds_and_reports_unresolved(self):
        lengths, widths, budgets = self.inputs(5.0)
        ids = sorted(budgets)
        bounds = {cid: (-20.0, 40.0) for cid in ids}
        bounds["C00"] = (-0.1, 0.1)
        bounds["C01"] = (-0.1, 0.1)
        result = resolve_lateral_overlaps_v379(
            make_run(), vehicle_length_m_by_car=lengths, vehicle_width_m_by_car=widths,
            max_lateral_adjustment_m_by_car=budgets, lateral_bounds_m_by_car=bounds,
        )
        self.assertEqual(len(result.unresolved_conflicts), 2)
        for cid, rows in result.run.samples_by_car.items():
            for row in rows:
                self.assertGreaterEqual(row.lateral_offset_m, bounds[cid][0])
                self.assertLessEqual(row.lateral_offset_m, bounds[cid][1])

    def test_rejects_missing_budget(self):
        lengths, widths, budgets = self.inputs()
        budgets.pop("C17")
        with self.assertRaises(ValueError):
            resolve_lateral_overlaps_v379(
                make_run(), vehicle_length_m_by_car=lengths, vehicle_width_m_by_car=widths,
                max_lateral_adjustment_m_by_car=budgets,
            )


if __name__ == "__main__":
    unittest.main()
