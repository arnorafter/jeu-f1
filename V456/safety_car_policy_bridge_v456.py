"""V456 — adapter from V127 live incident policy to the V455 late-race rule.

This is a policy adapter and decision trace. V101/V127 currently expose only a
per-lap Safety Car boolean; they do not execute red-flag stoppage or extend the
race by three restart laps. V456 therefore preserves the full procedure
instruction in its trace and never claims the physical restart has run.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Callable

from f1_incident_physical_context_v127 import (
    SafetyCarDecisionV127,
    SafetyCarPolicyContextV127,
)
from safety_car_restart_policy_v455 import (
    SafetyCarRestartActionV455,
    SafetyCarRestartDecisionV455,
    decide_safety_car_restart_v455,
)


@dataclass(frozen=True)
class SafetyCarControlRecordV456:
    lap: int
    deployed: bool
    engine_safety_car_active: bool
    restart_action: SafetyCarRestartActionV455
    restart_laps: int
    reason: str
    restart_laps: int = 0


DeploymentPolicyV456 = Callable[[SafetyCarPolicyContextV127], bool]


class SafetyCarPolicyBridgeV456:
    """Callable V127 policy that applies V455 and records restart instructions.

    Pass an instance directly as run_incident_driven_race_v127's
    safety_car_policy. The deployment callback remains caller-owned: V456 does
    not invent incident thresholds or decide which incident warrants a car.
    """

    def __init__(self, deployment_policy: DeploymentPolicyV456):
        if not callable(deployment_policy):
            raise TypeError("V456 requires a callable deployment_policy")
        self._deployment_policy = deployment_policy
        self.records: list[SafetyCarControlRecordV456] = []
        self._restart_laps_remaining = 0

    def __call__(self, context: SafetyCarPolicyContextV127) -> SafetyCarDecisionV127:
        state = context.race_state
        deployed = self._deployment_policy(context)
        if type(deployed) is not bool:
            raise TypeError("V456 deployment_policy must return bool")

        if self._restart_laps_remaining > 0:
            self._restart_laps_remaining -= 1
            self.records.append(SafetyCarControlRecordV456(
                lap=state.lap, deployed=deployed, engine_safety_car_active=False,
                restart_action=SafetyCarRestartActionV455.NO_ACTION,
                restart_laps=0,
                reason="Fixed three-lap restart is underway; another Safety Car cannot extend it.",
            ))
            return SafetyCarDecisionV127(
                active=False,
                reason="V456/FIXED_RESTART: racing continues during the fixed three-lap restart.",
                incident_ids=(), restart_laps=0,
            )

        decision: SafetyCarRestartDecisionV455 = decide_safety_car_restart_v455(
            race_laps=state.race_laps,
            current_lap=state.lap,
            safety_car_deployed=deployed,
        )
        restart_laps = decision.restart_laps
        if restart_laps == 3:
            self._restart_laps_remaining = 3
        self.records.append(SafetyCarControlRecordV456(
            lap=state.lap,
            deployed=deployed,
            engine_safety_car_active=deployed,
            restart_action=decision.action,
            restart_laps=decision.restart_laps,
            reason=decision.reason,
        ))
        incident_ids = tuple(item.incident_id for item in context.incidents.incidents)
        return SafetyCarDecisionV127(
            active=deployed,
            reason=f"V456/{decision.action.value}: {decision.reason}",
            incident_ids=incident_ids if deployed else (),
            restart_laps=restart_laps,
        )


__all__ = [
    "SafetyCarControlRecordV456",
    "DeploymentPolicyV456",
    "SafetyCarPolicyBridgeV456",
]
