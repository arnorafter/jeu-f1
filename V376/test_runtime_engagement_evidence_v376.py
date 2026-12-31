import unittest

from f1_intralap_window_detector_v92 import TelemetrySampleV92
from simple_inside_outside_v374 import TurnDirectionV374
from V161.f1_time_step_motion_engine_v161 import (
    MotionFrameV161, MotionRunV161, MotionStateV161,
)
from V165.f1_motion_run_progress_adapter_v165 import record_motion_run_v165
from V157.f1_race_progress_stream_v157 import to_v92_samples_v157
from V375.lateral_path_v375 import LateralControlPointV375, LateralPathProfileV375
from runtime_engagement_evidence_v376 import (
    derive_pre_apex_engagement_v376, classify_runtime_engagement_v376,
)


def pair_samples(attacker_offset=2.0, defender_offset=-2.0,
                 defender_distance=93.0, synchronized=True):
    rows = []
    for timestamp, attacker_distance, defender_d in (
        (0.0, 80.0, 78.0),
        (0.5, 95.0, defender_distance),
        (1.0, 110.0, 108.0),
    ):
        rows.append(TelemetrySampleV92(
            "ATTACKER", 1, timestamp, attacker_distance, 180.0,
            70.0, 0.0, 0.2, attacker_offset,
        ))
        rows.append(TelemetrySampleV92(
            "DEFENDER", 1, timestamp if synchronized else timestamp + 0.01,
            defender_d, 180.0, 70.0, 0.0, 0.2, defender_offset,
        ))
    return rows


class RuntimeEngagementEvidenceV376Tests(unittest.TestCase):
    def derive(self, rows, **overrides):
        args = dict(
            attacker_car_id="ATTACKER",
            defender_car_id="DEFENDER",
            circuit_length_m=5000.0,
            apex_distance_m=100.0,
            turn_direction=TurnDirectionV374.RIGHT,
            max_longitudinal_gap_m=3.0,
        )
        args.update(overrides)
        return derive_pre_apex_engagement_v376(rows, **args)

    def test_synchronized_inside_attacker_is_confirmed_before_apex(self):
        result = self.derive(pair_samples())
        self.assertIsNotNone(result)
        self.assertEqual(result.observation_timestamp_s, 0.5)
        self.assertAlmostEqual(result.longitudinal_gap_m, 2.0)
        self.assertTrue(result.evidence.attacker_significantly_alongside_before_apex)
        self.assertEqual(result.evidence.attacker_lateral_offset_m, 2.0)
        self.assertEqual(result.evidence.defender_lateral_offset_m, -2.0)

    def test_gap_above_explicit_threshold_is_not_confirmed(self):
        result = self.derive(pair_samples(defender_distance=88.0))
        self.assertIsNotNone(result)
        self.assertAlmostEqual(result.longitudinal_gap_m, 7.0)
        self.assertFalse(result.evidence.attacker_significantly_alongside_before_apex)

    def test_missing_signed_offset_returns_no_evidence(self):
        result = self.derive(pair_samples(defender_offset=None))
        self.assertIsNone(result)

    def test_no_shared_timestamp_returns_no_evidence(self):
        result = self.derive(pair_samples(synchronized=False))
        self.assertIsNone(result)

    def test_left_turn_uses_measured_negative_inside_offset(self):
        result = self.derive(
            pair_samples(attacker_offset=-2.0, defender_offset=2.0),
            turn_direction=TurnDirectionV374.LEFT,
        )
        self.assertIsNotNone(result)
        self.assertTrue(result.evidence.attacker_significantly_alongside_before_apex)

    def test_measured_evidence_flows_into_frozen_v374_rule(self):
        result = classify_runtime_engagement_v376(
            pair_samples(),
            attacker_car_id="ATTACKER",
            defender_car_id="DEFENDER",
            circuit_length_m=5000.0,
            apex_distance_m=100.0,
            turn_direction=TurnDirectionV374.RIGHT,
            max_longitudinal_gap_m=3.0,
        )
        self.assertIsNotNone(result)
        engagement, decision = result
        self.assertTrue(engagement.evidence.attacker_significantly_alongside_before_apex)
        self.assertTrue(decision.outside_driver_must_leave_space)
        self.assertFalse(decision.outside_driver_must_concede_position)

    def test_v161_v165_v157_stream_can_supply_measured_engagement(self):
        car_ids = tuple(f"CAR-{index:02d}" for index in range(18))
        frames = []
        distances = {
            "CAR-00": (80.0, 95.0, 110.0),
            "CAR-01": (78.0, 93.0, 108.0),
        }
        for frame_index, timestamp in enumerate((0.0, 0.5, 1.0)):
            vehicles = {}
            for car_index, car_id in enumerate(car_ids):
                distance = (
                    distances[car_id][frame_index]
                    if car_id in distances else 300.0 + car_index * 100.0 + frame_index * 10.0
                )
                vehicles[car_id] = MotionStateV161(
                    car_id, distance, 180.0, 70.0, 0.0, 0.2
                )
            frames.append(MotionFrameV161(timestamp, vehicles))
        run = MotionRunV161(tuple(frames), 5000.0, 0.5)
        profiles = {
            car_id: LateralPathProfileV375.from_controls(
                [LateralControlPointV375(0.0, 2.0 if car_id == "CAR-00" else
                                         -2.0 if car_id == "CAR-01" else 0.0)],
                5000.0,
            )
            for car_id in car_ids
        }
        result = record_motion_run_v165(
            "Imola", car_ids, run, lateral_profiles_by_car=profiles
        )
        samples = to_v92_samples_v157(result.stream)
        decision = classify_runtime_engagement_v376(
            samples,
            attacker_car_id="CAR-00",
            defender_car_id="CAR-01",
            circuit_length_m=5000.0,
            apex_distance_m=100.0,
            turn_direction=TurnDirectionV374.RIGHT,
            max_longitudinal_gap_m=3.0,
        )
        self.assertIsNotNone(decision)
        evidence, ruling = decision
        self.assertAlmostEqual(evidence.longitudinal_gap_m, 2.0)
        self.assertTrue(ruling.outside_driver_must_leave_space)
        self.assertFalse(ruling.outside_driver_must_concede_position)

    def test_threshold_is_mandatory_and_not_guessed(self):
        with self.assertRaises(TypeError):
            derive_pre_apex_engagement_v376(
                pair_samples(), attacker_car_id="ATTACKER",
                defender_car_id="DEFENDER", circuit_length_m=5000.0,
                apex_distance_m=100.0, turn_direction=TurnDirectionV374.RIGHT,
            )


if __name__ == "__main__":
    unittest.main(verbosity=2)
