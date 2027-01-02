import unittest
from types import SimpleNamespace

from f1_incident_physical_context_v127 import IncidentFrameV127, IncidentObservationV127
from safety_car_restart_policy_v455 import SafetyCarRestartActionV455 as Action
from safety_car_policy_bridge_v456 import SafetyCarPolicyBridgeV456


def context(lap, race_laps=60, incidents=()):
    return SimpleNamespace(
        race_state=SimpleNamespace(lap=lap, race_laps=race_laps),
        incidents=IncidentFrameV127(lap, tuple(incidents)),
    )


class SafetyCarPolicyBridgeV456Tests(unittest.TestCase):
    def test_adapter_can_be_used_as_v127_policy_and_preserves_normal_sc(self):
        bridge = SafetyCarPolicyBridgeV456(lambda ctx: bool(ctx.incidents.incidents))
        incident = IncidentObservationV127("I-57", 57, "blocked-car")
        decision = bridge(context(57, incidents=(incident,)))
        self.assertTrue(decision.active)
        self.assertEqual(bridge.records[-1].restart_action, Action.NORMAL_SAFETY_CAR)
        self.assertEqual(decision.incident_ids, ("I-57",))

    def test_late_sc_emits_red_flag_and_three_lap_instruction(self):
        bridge = SafetyCarPolicyBridgeV456(lambda ctx: True)
        decision = bridge(context(58))
        record = bridge.records[-1]
        self.assertTrue(decision.active)
        self.assertEqual(record.restart_action, Action.RED_FLAG_THREE_LAP_RESTART)
        self.assertEqual(record.restart_laps, 3)
        self.assertIn("red_flag_three_lap_restart", decision.reason)

    def test_prior_sc_does_not_change_late_restart_rule(self):
        bridge = SafetyCarPolicyBridgeV456(lambda ctx: ctx.race_state.lap in (12, 59))
        bridge(context(12))
        bridge(context(59))
        self.assertEqual(
            bridge.records[-1].restart_action,
            Action.RED_FLAG_THREE_LAP_RESTART,
        )

    def test_no_deployment_does_not_trigger_restart(self):
        bridge = SafetyCarPolicyBridgeV456(lambda ctx: False)
        decision = bridge(context(60))
        self.assertFalse(decision.active)
        self.assertEqual(bridge.records[-1].restart_action, Action.NO_ACTION)

    def test_deployment_policy_must_return_boolean(self):
        bridge = SafetyCarPolicyBridgeV456(lambda ctx: 1)
        with self.assertRaisesRegex(TypeError, "must return bool"):
            bridge(context(58))


if __name__ == "__main__":
    unittest.main()
