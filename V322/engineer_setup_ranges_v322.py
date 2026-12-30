""""V322 — real numeric engineer recommendation intervals for eight setup controls."""
from __future__ import annotations
from collections import Counter
import math
from typing import Any
from V114.f1_new_game_setup_v114 import OFFICIAL_GPS, load_official_roster_v114
from V115.f1_simplified_circuit_geometry_v115 import load_simplified_circuit_geometry_v115
from V236.free_practice_planner_v236 import PROGRAMS, PARAMETER_ORDER, PARAMETER_LABELS, _information_width
from V254.ai_free_practice_agent_v254 import _geometry_baseline

VERSION = "V322"

def build_engineer_setup_ranges_v322(gp: Any, programs: Any = (), teammate_parameters: Any = (), driver: Any = None) -> dict[str, Any]:
    """Build eight numeric recommendation intervals for zero to three sessions."""
    if not isinstance(gp, str) or gp not in OFFICIAL_GPS:
        raise ValueError("V322 requires one of the 18 official Grand Prix")
    if not isinstance(programs, (list, tuple)) or len(programs) > 3:
        raise ValueError("V322 accepts zero to three free-practice programmes")
    if any(not isinstance(program, str) or program not in PROGRAMS for program in programs):
        raise ValueError("V322 contains an unknown free-practice programme")
    if not isinstance(teammate_parameters, (list, tuple)):
        raise ValueError("V322 teammate_parameters must be a list")
    if len(teammate_parameters) not in (0, 2):
        raise ValueError("V322 requires zero or exactly two teammate parameters")
    if teammate_parameters and len(programs) != 3:
        raise ValueError("V322 teammate feedback is only available after all three sessions")
    if any(not isinstance(key, str) or key not in PARAMETER_ORDER for key in teammate_parameters):
        raise ValueError("V322 contains an unknown teammate parameter")
    if len(set(teammate_parameters)) != len(teammate_parameters):
        raise ValueError("V322 teammate parameters must be distinct")
    driver_profile = None
    if driver == "":
        driver = None
    if driver is not None:
        if not isinstance(driver, str) or not driver:
            raise ValueError("V322 driver must be an official roster name")
        driver_profile = next((row for row in load_official_roster_v114() if row["driver"] == driver), None)
        if driver_profile is None:
            raise ValueError("V322 driver must match an official roster entry")
    setup_skill = int(driver_profile["setup"]) if driver_profile else None
    engineer_error_radius = max(4, min(42, round(42 - .78 * (setup_skill - 60)))) if setup_skill is not None else 42

    counts = Counter(key for program in programs for key in PROGRAMS[program])
    eligible = [key for key in PARAMETER_ORDER if counts[key] == 0]
    selected = list(teammate_parameters)
    if selected and not set(selected).issubset(eligible):
        raise ValueError("V322 teammate feedback can only cover parameters not tested in sessions")
    geometry = next((row for row in load_simplified_circuit_geometry_v115() if row["gp"] == gp), None)
    if geometry is None:
        raise ValueError(f"V322 geometry unavailable for official Grand Prix {gp}")
    estimates = _geometry_baseline(geometry)
    if not isinstance(estimates, dict) or set(estimates) != set(PARAMETER_ORDER):
        raise ValueError("V322 engineer geometry estimate must contain exactly the eight setup controls")
    for key in PARAMETER_ORDER:
        value = estimates[key]
        if (isinstance(value, bool) or not isinstance(value, (int, float))
                or not math.isfinite(value) or not 0 <= value <= 100):
            raise ValueError(f"V322 engineer geometry estimate for {key} must be finite and within 0..100")

    rows = []
    for key in PARAMETER_ORDER:
        count = counts[key]
        has_teammate = key in selected
        width = 30 if has_teammate else _information_width(count)
        radius = max(2, min(engineer_error_radius, int(round(width / 2))))
        estimate = int(estimates[key])
        rows.append({
            "key": key, "label": PARAMETER_LABELS[key], "estimate": estimate,
            "range_min": max(0, estimate - radius), "range_max": min(100, estimate + radius),
            "information_width_points": width, "error_radius_points": radius,
            "test_count": count, "teammate_feedback": has_teammate,
        })
    finalized = len(programs) == 3 and len(selected) == 2
    return {
        "version": VERSION, "gp": gp,
        "driver": driver if driver_profile else None,
        "driver_setup_skill": setup_skill,
        "engineer_error_radius_points": engineer_error_radius,
        "session_count": len(programs),
        "sessions": [{"session": i + 1, "program": p, "parameters": list(PROGRAMS[p])} for i, p in enumerate(programs)],
        "tested_parameter_count": sum(1 for key in PARAMETER_ORDER if counts[key] > 0),
        "teammate_eligible_parameters": eligible,
        "ready_for_teammate_feedback": len(programs) == 3 and len(eligible) >= 2,
        "selected_teammate_parameters": selected, "parameters": rows,
        "finalized": finalized, "setup_scale": [0, 100],
        "estimate_provenance": "V254_COARSE_PUBLIC_CIRCUIT_GEOMETRY_ENGINEER_ESTIMATE",
        "information_policy": "V236: 0 tests=70; 1=30; 2=13; 3+=5; teammate clue on untested parameter=30",
        "range_policy": "estimate +/- min(round(information_width_points / 2), driver_engineer_error_radius), minimum radius 2, endpoints clamped to 0..100",
        "hidden_optima": True, "lap_time_penalty_calculated": False,
        "automatic_setup_selection": False,
    }

__all__ = ["VERSION", "build_engineer_setup_ranges_v322"]
