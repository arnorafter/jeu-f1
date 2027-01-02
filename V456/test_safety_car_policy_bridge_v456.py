import sys
import types
import unittest
from dataclasses import dataclass
from types import SimpleNamespace

# Isolate this policy unit test from V127's historical physics dependency tree.
# The production bridge still returns the real V127 decision class at runtime.
v127_stub = types.ModuleType("f1_incident_physical_context_v127")

@dataclass(frozen=True)
class SafetyCarPolicyContextV127:
    race_state: object
    incidents: object

@dataclass(frozen=True)
class SafetyCarDecisionV127:
    active: bool
    reason: str
    incident_ids: tuple = ()
    restart_laps: int = 0

@dataclass(frozen=True)
class IncidentObservationV127:
    incident_id: str
    lap: int
    incident_type: str

@dataclass(frozen=True)
class IncidentFrameV127:
    lap: int
    incidents: tuple

v127_stub.SafetyCarPolicyContextV127 = SafetyCarPolicyContextV127
v127_stub.SafetyCarDecisionV127 = SafetyCarDecisionV127
v127_stub.IncidentObservationV127 = IncidentObservationV127
v127_stub.IncidentFrameV127 = IncidentFrameV127
sys.modules["f1_incident_physical_context_v127"] = v127_stub

from safety_car_restart_policy_v455 import SafetyCarRestartActionV455 as Action
from safety_car_policy_bridge_v456 import SafetyCarPolicyBridgeV456


def context(lap, race_laps=60, incidents=()):
    return SimpleNamespace(
        race_state=SimpleNamespace(lap=lap, race_laps=race_laps),
        incidents=IncidentFrameV127(lap, tuple(incidents)),
    )


class SafetyCarPolicyBridgeV456Tests(unittest.TestCase):
    def test_adapter_emits_normal_safety_car_decision(self):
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
        self.assertEqual(decision.restart_laps, 3)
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

    def test_second_safety_car_during_restart_is_ignored(self):
        bridge = SafetyCarPolicyBridgeV456(lambda ctx: True)
        first = bridge(context(58))
        self.assertEqual(first.restart_laps, 3)
        for lap in (61, 62, 63):
            repeated = bridge(context(lap))
            self.assertFalse(repeated.active)
            self.assertEqual(repeated.restart_laps, 0)

    def test_deployment_policy_must_return_boolean(self):
        bridge = SafetyCarPolicyBridgeV456(lambda ctx: 1)
        with self.assertRaisesRegex(TypeError, "must return bool"):
            bridge(context(58))


if __name__ == "__main__":
    unittest.main()
