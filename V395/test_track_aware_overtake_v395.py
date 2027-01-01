"""V395 integration tests for a real-track overtake pipeline."""
import unittest

from V377.lateral_motion_v377 import LateralMotionRunV377, LateralMotionSampleV377
from V395.track_aware_overtake_v395 import run_track_aware_overtake_v395

IDS = tuple(f"C{i:02d}" for i in range(18))
TIMES = (0.0, 2.0, 4.0, 6.0, 8.0)


def make_source(circuit_length):
    attacker = (92.0, 106.0, 120.0, 136.0, 150.0)
    defender = (100.0, 110.0, 120.0, 130.0, 140.0)
    rows = {}
    for index, cid in enumerate(IDS):
        if cid == "C00":
            distances = attacker
        elif cid == "C01":
            distances = defender
        else:
            distances = tuple(300.0 + index * 50.0 + i * 5.0 for i in range(len(TIMES)))
        rows[cid] = tuple(
            LateralMotionSampleV377(t, d, 180.0, 0.0)
            for t, d in zip(TIMES, distances)
        )
    return LateralMotionRunV377(circuit_length, rows)


class V395Tests(unittest.TestCase):
    def run_case(self, scenario_id="inside_pass"):
        from V394.track_geometry_loader_v394 import load_track_geometry_v394
        circuit = load_track_geometry_v394("Monza")
        limits = {cid: 3.0 for cid in IDS}
        accelerations = {cid: 5.0 for cid in IDS}
        lengths = {cid: 4.5 for cid in IDS}
        widths = {cid: 2.0 for cid in IDS}
        return run_track_aware_overtake_v395(
            make_source(circuit.geometry.circuit_length_m),
            circuit_name="Monza",
            scenario_id=scenario_id,
            attacker_id="C00", defender_id="C01",
            max_lateral_speed_mps_by_car=limits,
            max_lateral_accel_mps2_by_car=accelerations,
            vehicle_length_m_by_car=lengths,
            vehicle_width_m_by_car=widths,
            envelope_radius_m=0.75,
            initial_attacker_deficit_m=8.0,
            maximum_side_by_side_gap_m=4.1,
            required_exit_lead_m=4.0,
        )

    def test_authored_scenario_runs_through_real_monza_geometry(self):
        result = self.run_case()
        self.assertEqual(result.circuit.quality_status, "accepted_for_pilot")
        self.assertEqual(result.geometry_audit.checked_timestamps, len(TIMES))
        self.assertEqual(result.geometry_audit.attacker_id, "C00")
        self.assertEqual(result.geometry_audit.defender_id, "C01")
        self.assertEqual(result.provenance, "V395_V385_V394_V393_TRACK_AWARE_OVERTAKE_PIPELINE")

    def test_imola_runs_through_track_aware_pipeline_with_explicit_provisional_opt_in(self):
        from V394.track_geometry_loader_v394 import load_track_geometry_v394
        circuit = load_track_geometry_v394("Imola", allow_unvalidated=True)
        result = run_track_aware_overtake_v395(
            make_source(circuit.geometry.circuit_length_m),
            circuit_name="Imola",
            scenario_id="inside_pass",
            attacker_id="C00", defender_id="C01",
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
        self.assertEqual(result.circuit.quality_status, "gameplay_locked_9m_uniform_corridor")
        self.assertEqual(result.geometry_audit.checked_timestamps, len(TIMES))
        self.assertEqual(result.geometry_audit.attacker_id, "C00")
        self.assertEqual(result.geometry_audit.defender_id, "C01")
        self.assertIsNotNone(result.track_limits_sampled_clear)
        self.assertEqual(result.provenance, "V395_V385_V394_V393_TRACK_AWARE_OVERTAKE_PIPELINE")

    def test_default_pipeline_refuses_unaudited_circuit(self):
        from V394.track_geometry_loader_v394 import load_track_geometry_v394
        circuit = load_track_geometry_v394("Canada", allow_unvalidated=True)
        with self.assertRaises(ValueError):
            run_track_aware_overtake_v395(
                make_source(circuit.geometry.circuit_length_m),
                circuit_name="Canada", scenario_id="inside_pass",
                attacker_id="C00", defender_id="C01",
                max_lateral_speed_mps_by_car={cid: 3.0 for cid in IDS},
                max_lateral_accel_mps2_by_car={cid: 5.0 for cid in IDS},
                vehicle_length_m_by_car={cid: 4.5 for cid in IDS},
                vehicle_width_m_by_car={cid: 2.0 for cid in IDS},
                envelope_radius_m=0.75,
                initial_attacker_deficit_m=8.0,
                maximum_side_by_side_gap_m=4.1,
                required_exit_lead_m=4.0,
            )


if __name__ == "__main__":
    unittest.main()
