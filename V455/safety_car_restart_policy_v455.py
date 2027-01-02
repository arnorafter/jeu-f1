"""V455 — simple late Safety Car / red-flag restart rule.

Only the already-approved late-race restart rule is encoded here. This module
does not generate incidents, choose when a Safety Car is deployed, or change
ordinary Safety Car behaviour.
"""
from dataclasses import dataclass
from enum import Enum


class SafetyCarRestartActionV455(str, Enum):
    NO_ACTION = "no_action"
    NORMAL_SAFETY_CAR = "normal_safety_car"
    RED_FLAG_THREE_LAP_RESTART = "red_flag_three_lap_restart"
    CONTINUE_THREE_LAP_SPRINT = "continue_three_lap_sprint"
    FINISH_AT_SPRINT_END = "finish_at_sprint_end"


@dataclass(frozen=True)
class SafetyCarRestartDecisionV455:
    action: SafetyCarRestartActionV455
    restart_laps: int
    reason: str


def decide_safety_car_restart_v455(
    *,
    race_laps: int,
    current_lap: int,
    safety_car_deployed: bool,
    sprint_active: bool = False,
) -> SafetyCarRestartDecisionV455:
    """Apply the late-race rule; a sprint is never extended by another SC.

    A first Safety Car on any of the final three scheduled laps triggers a red
    flag and a fresh three-lap restart, regardless of earlier Safety Cars.
    During that three-lap restart, another Safety Car does not create another
    restart: the race finishes at the end of the already-fixed three laps.
    """
    if isinstance(race_laps, bool) or not isinstance(race_laps, int):
        raise TypeError("race_laps must be an integer")
    if isinstance(current_lap, bool) or not isinstance(current_lap, int):
        raise TypeError("current_lap must be an integer")
    if race_laps < 3:
        raise ValueError("race_laps must be at least 3")
    if current_lap < 1:
        raise ValueError("current_lap must be positive")
    if not sprint_active and current_lap > race_laps:
        raise ValueError("current_lap cannot exceed race_laps before the restart")

    if sprint_active:
        if safety_car_deployed:
            return SafetyCarRestartDecisionV455(
                SafetyCarRestartActionV455.FINISH_AT_SPRINT_END, 0,
                "A Safety Car during the fixed three-lap restart does not extend it; finish at its end.",
            )
        return SafetyCarRestartDecisionV455(
            SafetyCarRestartActionV455.CONTINUE_THREE_LAP_SPRINT, 0,
            "Continue the already-fixed three-lap restart.",
        )

    if not safety_car_deployed:
        return SafetyCarRestartDecisionV455(
            SafetyCarRestartActionV455.NO_ACTION, 0, "No Safety Car deployment.",
        )

    if current_lap >= race_laps - 2:
        return SafetyCarRestartDecisionV455(
            SafetyCarRestartActionV455.RED_FLAG_THREE_LAP_RESTART, 3,
            "Late Safety Car: red flag, then exactly three restart laps, even if an earlier Safety Car occurred.",
        )

    return SafetyCarRestartDecisionV455(
        SafetyCarRestartActionV455.NORMAL_SAFETY_CAR, 0,
        "Safety Car before the final three scheduled laps; keep the existing normal procedure.",
    )


__all__ = [
    "SafetyCarRestartActionV455",
    "SafetyCarRestartDecisionV455",
    "decide_safety_car_restart_v455",
]
