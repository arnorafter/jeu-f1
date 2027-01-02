"""V453 end-to-end integration tests; all wheel evidence is synthetic QA."""
import unittest

from V377.lateral_motion_v377 import LateralMotionRunV377, LateralMotionSampleV377
from V394.track_geometry_loader_v394 import load_track_geometry_v394
from V450.vehicle_wheel_geometry_manifest_v450 import VehicleWheelGeometryEvidenceV450
from V453.production_wheel_manifest_overtake_v453 import (
    run_manifest_integrated_overtake_v453,
)

IDS = tuple(f"C{i:02d}" for i in range(18))
TIMES = (0.0, 2.0, 4.0, 6.0, 8.0)


def make_source(circuit_length):
    attacker = (92.0, 106.0, 120.0, 136.0, 150.0)
    defender = (100.0, 110.0, 120.0, 130.0, 140.0)
    rows = {}
    for index, cid in enumerate(IDS):
        distances = attacker if cid == "C00" else defender if cid == "C01" else tuple(
            300.0 + index * 50.0 + i * 5.0 for i in range(len(TIMES))
        )
        rows[cid] = tuple(
            LateralMotionSampleV377(t, d, 180.0, 0.0)
            for t, d in zip(TIMES, distances)
        )
    return LateralMotionRunV377(circuit_length, rows)


def evidence():
    return tuple(
        VehicleWheelGeometryEvidenceV450(
            cid, 2.8, 1.6, "Synthetic QA fixture",
            f"fixture-{cid}.json", "QA-only", f"QA vehicle {cid}",
            "test-only", "a" * 64,
        )
        for cid in IDS
    )


class V453Tests(unittest.TestCase):
    def setUp(self):
        self.circuit = load_track_geometry_v394("Monza")
        self.source = make_source(self.circuit.geometry.circuit_length_m)
        self.kwargs = dict(
            circuit_name="Monza",
            scenario_id="inside_pass",
            attacker_id="C00",
            defender_id="C01",
            max_lateral_speed_mps_by_car={cid: 3.0 for cid in IDS},
            max_lateral_accel_mps2_by_car={cid: 5.0 for cid in IDS},
            vehicle_length_m_by_car={cid: 4.5 for cid in IDS},
            vehicle_width_m_by_car={cid: 2.0 for cid in IDS},
            roster_ids=IDS,
            wheel_geometry_records=evidence(),
            envelope_radius_m=0.75,
            initial_attacker_deficit_m=8.0,
            maximum_side_by_side_gap_m=4.1,
            required_exit_lead_m=4.0,
        )

    def test_manifest_is_wired_through_v395_and_matches_v452_audit(self):
        result = run_manifest_integrated_overtake_v453(self.source, **self.kwargs)
        self.assertEqual(result.provenance, "V453_V451_V395_V452_SOURCE_BACKED_WHEEL_MANIFEST_PIPELINE")
        self.assertEqual(result.manifest_geometry_audit, result.pipeline_run.geometry_audit)
        self.assertEqual(result.manifest_geometry_audit.checked_timestamps, len(TIMES))
        self.assertEqual(result.manifest_geometry_audit.attacker_id, "C00")
        self.assertEqual(result.manifest_geometry_audit.defender_id, "C01")

    def test_rejects_roster_that_does_not_match_simulation(self):
        bad = dict(self.kwargs)
        bad["roster_ids"] = ("OTHER",) + IDS[1:]
        with self.assertRaisesRegex(ValueError, "must match the 18 cars"):
            run_manifest_integrated_overtake_v453(self.source, **bad)


    def test_rejects_malformed_roster_before_set_comparison(self):
        bad = dict(self.kwargs)
        bad["roster_ids"] = ([],) + IDS[1:]
        with self.assertRaisesRegex(ValueError, "exactly 18 non-empty"):
            run_manifest_integrated_overtake_v453(self.source, **bad)

    def test_rejects_incomplete_18_car_manifest(self):
        bad = dict(self.kwargs)
        bad["wheel_geometry_records"] = evidence()[:-1]
        with self.assertRaisesRegex(ValueError, "exactly one"):
            run_manifest_integrated_overtake_v453(self.source, **bad)

    def test_rejects_malformed_dimension_before_running_pipeline(self):
        bad = list(evidence())
        item = bad[0]
        bad[0] = VehicleWheelGeometryEvidenceV450(
            item.car_id, True, item.wheel_track_m, item.issuing_body,
            item.source_file, item.revision_date, item.vehicle_specification,
            item.licence, item.sha256,
        )
        kwargs = dict(self.kwargs)
        kwargs["wheel_geometry_records"] = tuple(bad)
        with self.assertRaisesRegex(ValueError, "numeric value"):
            run_manifest_integrated_overtake_v453(self.source, **kwargs)


if __name__ == "__main__":
    unittest.main(verbosity=2)
