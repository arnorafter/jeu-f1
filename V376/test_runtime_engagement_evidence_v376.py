import unittest

from f1_intralap_window_detector_v92 import TelemetrySampleV92
from simple_inside_outside_v374 import TurnDirectionV374
from runtime_engagement_evidence_v376 import (\n    derive_pre_apex_engagement_v376, classify_runtime_engagement_v376,\n)


def pair_samples(attacker_offset=2.0, defender_offset=-2.0,
                 defender_distance=93.0, synchronized=True):
    rows = []
    for timestamp, attacker_distance, defender_d in (
        (0.0, 80.0, 78.0),
        (1.0, 95.0, defender_distance),
        (2.0, 110.0, 108.0),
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
        self.assertEqual(result.observation_timestamp_s, 1.0)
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

    def test_threshold_is_mandatory_and_not_guessed(self):
        with self.assertRaises(TypeError):
            derive_pre_apex_engagement_v376(
                pair_samples(), attacker_car_id="ATTACKER",
                defender_car_id="DEFENDER", circuit_length_m=5000.0,
                apex_distance_m=100.0, turn_direction=TurnDirectionV374.RIGHT,
            )


if __name__ == "__main__":
    unittest.main(verbosity=2)
