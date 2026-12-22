import unittest

from V161.f1_time_step_motion_engine_v161 import (
    CarDynamicsV161, TrackProfileV161, TrackSpeedPointV161,
)
from V92.f1_intralap_window_detector_v92 import PassWindowV92
from V155.f1_geometric_duel_resolution_v155 import (
    DriverDuelContextV155, PassingWindowGeometryV155,
)
from V163.f1_longitudinal_duel_pipeline_v163 import run_duel_pipeline_v163

CAR_IDS = tuple(f"CAR-{i:02d}" for i in range(1, 19))
CIRCUIT = "Synthetic longitudinal test"
TRACK = TrackProfileV161(5000.0, [
    TrackSpeedPointV161(0.0, 300.0),
    TrackSpeedPointV161(2000.0, 300.0),
    TrackSpeedPointV161(4000.0, 300.0),
])
OPPORTUNITY = PassWindowV92(
    CIRCUIT, "TEST-01", 1000.0, 0.8, 1.5, 0.15,
    True, "MODEL_ESTIMATE_NOT_EMPIRICAL",
)
GEOMETRY = PassingWindowGeometryV155("TEST-01", 1000.0, 1060.0, 1.5)


def run_case(attacker_accel, defender_accel, opportunity=OPPORTUNITY):
    cars = []
    for cid in CAR_IDS:
        if cid == "CAR-01":
            accel, distance = defender_accel, 900.0
        elif cid == "CAR-02":
            # Keep both cases inside the V92 entry-gap threshold. The faster
            # attacker starts farther back so the pass occurs within, not
            # before, the measured V92/V155 window.
            initial_gap_m = 50.0 if attacker_accel > defender_accel else 20.0
            accel, distance = attacker_accel, 900.0 - initial_gap_m
        else:
            accel, distance = 1.0, 100.0
        cars.append(CarDynamicsV161(
            cid, accel, 8.0, 300.0, response_s=0.35,
            initial_speed_kmh=108.0 if cid in {"CAR-01", "CAR-02"} else 18.0,
            initial_distance_m=distance,
        ))
    contexts = {
        cid: DriverDuelContextV155(cid, 80.0, 70.0) for cid in CAR_IDS
    }
    return run_duel_pipeline_v163(
        CIRCUIT, TRACK, cars, [opportunity], [GEOMETRY], contexts,
        duration_s=8.0, dt_s=0.05,
    )


class LongitudinalDuelPipelineV163Tests(unittest.TestCase):
    def test_v161_to_v160_to_v92_to_v155_confirms_pass(self):
        result = run_case(attacker_accel=8.0, defender_accel=1.0)
        self.assertEqual(result.provenance, "SIMULATION_GENERATED")
        self.assertEqual(result.telemetry_sample_count, len(result.motion_run.frames) * 18)
        self.assertEqual(len(result.detected_opportunities), 1)
        self.assertEqual(len(result.resolved_duels), 1)
        duel = result.resolved_duels[0]
        self.assertEqual(duel.attacker_car_id, "CAR-02")
        self.assertEqual(duel.defender_car_id, "CAR-01")
        self.assertEqual(duel.outcome, "PASS_COMPLETED")
        self.assertGreater(duel.exit_order_gap_s, 0)

    def test_same_pipeline_records_defended_position(self):
        result = run_case(attacker_accel=1.0, defender_accel=8.0)
        self.assertEqual(result.provenance, "SIMULATION_GENERATED")
        self.assertEqual(len(result.detected_opportunities), 1)
        self.assertEqual(len(result.resolved_duels), 1)
        self.assertEqual(result.resolved_duels[0].outcome, "DEFENDED")

    def test_no_v92_opportunity_means_no_v155_duel(self):
        strict_window = PassWindowV92(
            CIRCUIT, "TEST-01", 1000.0, 0.8, 0.001, 0.15,
            True, "MODEL_ESTIMATE_NOT_EMPIRICAL",
        )
        result = run_case(attacker_accel=8.0, defender_accel=1.0,
                          opportunity=strict_window)
        self.assertEqual(result.detected_opportunities, ())
        self.assertEqual(result.resolved_duels, ())

    def test_requires_context_for_all_eighteen_cars(self):
        cars = [CarDynamicsV161(cid, 3, 8, 300) for cid in CAR_IDS]
        with self.assertRaises(ValueError):
            run_duel_pipeline_v163(
                CIRCUIT, TRACK, cars, [OPPORTUNITY], [GEOMETRY], {},
                duration_s=1.0,
            )


if __name__ == "__main__":
    unittest.main()
