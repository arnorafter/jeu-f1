"""V446 integration tests: continuous inside/outside duels on all three circuits."""
import unittest

from V446.three_circuit_continuous_duels_v446 import (
    CIRCUITS, run_three_circuit_duel_probe_v446,
)


class V446ThreeCircuitContinuousDuelTests(unittest.TestCase):
    def test_all_three_circuits_run_inside_and_outside_through_v413(self):
        results = []
        for circuit_name in CIRCUITS:
            for pass_side in ("inside", "outside"):
                with self.subTest(circuit=circuit_name, side=pass_side):
                    result = run_three_circuit_duel_probe_v446(circuit_name, pass_side)
                    gate = result.continuous_gate
                    self.assertEqual(result.geometry_audit.overlap_count, 0)
                    self.assertTrue(gate.sampled_contact_free)
                    self.assertTrue(gate.swept_fully_certified_clear,
                                    f"{circuit_name}/{pass_side}: "
                                    f"{gate.swept_audit.unresolved_interval_count} unresolved intervals")
                    self.assertEqual(gate.swept_audit.unresolved_interval_count, 0)
                    self.assertTrue(result.accepted)
                    side_by_side = [
                        frame for frame in result.geometry_audit.frames
                        if frame.longitudinal_overlap
                    ]
                    self.assertTrue(side_by_side)
                    expected_inside = "C00" if pass_side == "inside" else "C01"
                    expected_turn = "left" if result.turn_sign > 0 else "right"
                    resolved_side_by_side = [
                        frame for frame in side_by_side
                        if frame.inside_car_id is not None
                        and frame.turn_direction == expected_turn
                    ]
                    self.assertTrue(resolved_side_by_side,
                                    f"{circuit_name}/{pass_side}: no resolved inside/outside frame")
                    self.assertTrue(all(frame.inside_car_id == expected_inside
                                        for frame in resolved_side_by_side))
                    self.assertEqual(result.source_run.provenance,
                                     "SIMULATION_GENERATED_WITH_EXPLICIT_LATERAL_TARGETS")
                    results.append({
                        "circuit": circuit_name,
                        "side": pass_side,
                        "station_m": round(result.turn_station_m, 1),
                        "overlap": result.geometry_audit.overlap_count,
                        "swept_unresolved": gate.swept_audit.unresolved_interval_count,
                        "accepted": result.accepted,
                        "width_evidence": result.width_evidence,
                    })
        self.assertEqual(len(results), 6)
        print({"V446_THREE_CIRCUIT_CONTINUOUS_DUELS": results})

    def test_zandvoort_does_not_invent_track_edge_margins(self):
        for side in ("inside", "outside"):
            result = run_three_circuit_duel_probe_v446("Zandvoort", side)
            self.assertEqual(result.width_evidence, "centreline_candidate_widths_unknown")
            self.assertTrue(all(
                frame.attacker_track_edge_margin_m is None
                and frame.defender_track_edge_margin_m is None
                for frame in result.geometry_audit.frames
            ))

    def test_unknown_circuit_is_rejected(self):
        with self.assertRaises(ValueError):
            run_three_circuit_duel_probe_v446("Unknown GP", "inside")

    def test_acceptance_is_invariant_to_probe_sampling_density(self):
        """A finer time grid must not change the continuous gate decision."""
        for circuit_name in CIRCUITS:
            for pass_side in ("inside", "outside"):
                with self.subTest(circuit=circuit_name, side=pass_side):
                    coarse = run_three_circuit_duel_probe_v446(
                        circuit_name, pass_side, sample_step_s=0.5
                    )
                    fine = run_three_circuit_duel_probe_v446(
                        circuit_name, pass_side, sample_step_s=0.25
                    )
                    self.assertEqual(coarse.accepted, fine.accepted)
                    self.assertTrue(coarse.accepted)
                    self.assertTrue(fine.accepted)
                    self.assertEqual(
                        coarse.continuous_gate.swept_audit.unresolved_interval_count, 0
                    )
                    self.assertEqual(
                        fine.continuous_gate.swept_audit.unresolved_interval_count, 0
                    )

    def test_invalid_probe_sampling_step_is_rejected(self):
        with self.assertRaises(ValueError):
            run_three_circuit_duel_probe_v446("Imola", "inside", sample_step_s=0.3)


if __name__ == "__main__":
    unittest.main(verbosity=2)
