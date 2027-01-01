"""V446 regression: continuous duel gate on the explicitly provisional Imola corridor."""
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


class ImolaContinuousDuelV446Tests(unittest.TestCase):
    def test_imola_requires_explicit_provisional_opt_in(self):
        with self.assertRaises(ValueError):
            load_track_geometry_v394("Imola")

    def test_imola_runs_through_continuous_gate_only_with_explicit_opt_in(self):
        circuit = load_track_geometry_v394("Imola", allow_unvalidated=True)
        self.assertEqual(circuit.quality_status, "provisional_9m_uniform_corridor")
        result = run_continuous_track_aware_duel_v445(
            make_source(circuit.geometry.circuit_length_m),
            circuit_name="Imola",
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
            allow_unvalidated_geometry=True,
        )
        self.assertEqual(
            result.track_aware_run.circuit.quality_status,
            "provisional_9m_uniform_corridor",
        )
        self.assertEqual(len(result.continuous_gate.swept_audit.intervals), len(TIMES) - 1)
        self.assertEqual(
            result.accepted,
            bool(result.track_aware_run.candidate_accepted
                 and result.continuous_gate.accepted
                 and result.continuous_gate.swept_fully_certified_clear),
        )


if __name__ == "__main__":
    unittest.main(verbosity=2)
