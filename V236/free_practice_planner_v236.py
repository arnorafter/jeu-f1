"""V236 — validated three-session free-practice information planner.

This module implements only the approved information-width rules. It never
reveals or invents a setup optimum and does not calculate lap-time penalties.
"""
from __future__ import annotations

from collections import Counter
from typing import Any

PROGRAMS = {
    "aerodynamics": ("front_wing", "rear_wing", "ride_height"),
    "mechanical_grip": ("ride_height", "suspension", "differential"),
    "braking": ("brake_balance", "suspension", "ride_height"),
    "speed_traction": ("engine_race_mode", "engine_qualifying_mode", "differential"),
}

PARAMETER_ORDER = (
    "front_wing", "rear_wing", "ride_height", "engine_race_mode",
    "engine_qualifying_mode", "suspension", "brake_balance", "differential",
)

PARAMETER_LABELS = {
    "front_wing": "Aileron avant",
    "rear_wing": "Aileron arrière",
    "ride_height": "Hauteur de caisse",
    "engine_race_mode": "Moteur — mode course",
    "engine_qualifying_mode": "Moteur — mode qualification",
    "suspension": "Suspension",
    "brake_balance": "Répartition du freinage",
    "differential": "Différentiel",
}


def _information_width(test_count: int) -> int:
    if test_count >= 3:
        return 5
    return {0: 70, 1: 30, 2: 13}[test_count]


def build_free_practice_report_v236(
    programs: Any,
    teammate_parameters: Any = (),
) -> dict[str, Any]:
    """Summarize exactly three free-practice sessions and optional teammate clues."""
    if not isinstance(programs, (list, tuple)) or len(programs) != 3:
        raise ValueError("V236 requires exactly three free-practice programs")
    if any(not isinstance(program, str) or program not in PROGRAMS for program in programs):
        raise ValueError("V236 contains an unknown free-practice program")
    if not isinstance(teammate_parameters, (list, tuple)):
        raise ValueError("V236 teammate_parameters must be a list")
    if len(teammate_parameters) not in (0, 2):
        raise ValueError("V236 requires either zero or exactly two teammate parameters")
    if any(not isinstance(key, str) or key not in PARAMETER_ORDER for key in teammate_parameters):
        raise ValueError("V236 contains an unknown teammate parameter")
    if len(set(teammate_parameters)) != len(teammate_parameters):
        raise ValueError("V236 teammate parameters must be distinct")

    counts = Counter(key for program in programs for key in PROGRAMS[program])
    eligible = [key for key in PARAMETER_ORDER if counts[key] == 0]
    selected = list(teammate_parameters)
    if selected and not set(selected).issubset(eligible):
        raise ValueError("V236 teammate feedback can only cover parameters not tested in sessions")

    rows = []
    for key in PARAMETER_ORDER:
        count = counts[key]
        has_teammate = key in selected
        rows.append({
            "key": key,
            "label": PARAMETER_LABELS[key],
            "test_count": count,
            "information_width_points": 30 if has_teammate else _information_width(count),
            "teammate_feedback": has_teammate,
        })

    return {
        "version": "V236",
        "session_count": 3,
        "sessions": [
            {"session": index + 1, "program": program, "parameters": list(PROGRAMS[program])}
            for index, program in enumerate(programs)
        ],
        "tested_parameter_count": sum(1 for key in PARAMETER_ORDER if counts[key] > 0),
        "teammate_eligible_parameters": eligible,
        "ready_for_teammate_feedback": len(eligible) >= 2,
        "selected_teammate_parameters": selected,
        "parameters": rows,
        "information_policy": "0 tests=70; 1=30; 2=13; 3+=5; teammate clue on untested parameter=30",
        "hidden_optima": True,
        "lap_time_penalty_calculated": False,
        "usage_policy": "approved_free_practice_information_rules_only_no_optimum_or_performance_invention",
    }


__all__ = ["PROGRAMS", "PARAMETER_ORDER", "PARAMETER_LABELS", "build_free_practice_report_v236"]
