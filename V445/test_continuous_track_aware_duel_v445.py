"""V445 regression tests for the continuous track-aware two-car acceptance gate."""
import unittest

from V377.lateral_motion_v377 import LateralMotionRunV377, LateralMotionSampleV377
from V394.track_geometry_loader_v394 import load_track_geometry_v394
from V445.continuous_track_aware_duel_v445 import run_continuous_track_aware_duel_v445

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


class V445Tests(unittest.TestCase):
    def run_case(self, circuit_name="Monza", max_subdivisions=4096):
        circuit = load_track_geometry_v394(circuit_name)
        return run_continuous_track_aware_duel_v445(
            make_source(circuit.geometry.circuit_length_m),
            circuit_name=circuit_name,
            scenario_id="inside_pass",
            attacker_id="C00",
            defender_id="C01",
            max_lateral_speed_mps_by_car={cid: 3.0 for cid in IDS},
            max_lateral_accel_mps2_by_car={cid: 5.0 for cid in IDS},
            vehicle_length_m_by_car={cid: 4.5 for cid in IDS},
            vehicle_width_m_by_car={cid: 2.0 for cid in IDS},
            envelope_radius_m=0.75,
            initial_attacker_deficit_m=8.0,
            maximum_side_by_side_gap_m=4.1,
            required_exit_lead_m=4.0,
            max_subdivisions=max_subdivisions,
        )

    def test_acceptance_requires_both_sampled_and_swept_clearance(self):
        result = self.run_case()
        self.assertEqual(result.track_aware_run.circuit.quality_status, "accepted_for_pilot")
        self.assertEqual(result.continuous_gate.sampled_contact_free,
                         result.track_aware_run.geometry_audit.overlap_count == 0)
        self.assertEqual(
            result.accepted,
            bool(result.track_aware_run.candidate_accepted
                 and result.continuous_gate.accepted
                 and result.continuous_gate.swept_fully_certified_clear),
        )
        self.assertEqual(
            result.continuous_gate.swept_audit.unresolved_interval_count,
            len(result.continuous_gate.swept_audit.intervals)
            - result.continuous_gate.swept_audit.certified_clear_interval_count,
        )
        self.assertEqual(
            result.provenance,
            "V445_V395_TRACK_GEOMETRY_PLUS_V413_CONTINUOUS_SWEPT_GATE",
        )

    def test_unaudited_circuit_remains_rejected_by_default(self):
        with self.assertRaises(ValueError):
            self.run_case("Canada")

    def test_swept_gate_rejects_invalid_subdivision_count(self):
        with self.assertRaises(ValueError):
            self.run_case(max_subdivisions=0)


if __name__ == "__main__":
    unittest.main(verbosity=2)
