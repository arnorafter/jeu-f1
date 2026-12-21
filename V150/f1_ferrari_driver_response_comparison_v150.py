"""V150 — controlled Ferrari driver-response comparison for Australia.

Compares the three official Ferrari profiles under identical race situations.
It reports only effects actually exposed by the V51 decision model. It does
not convert driver ratings into seconds or tune production physics.
"""
from __future__ import annotations

from typing import Any

from V114.f1_new_game_setup_v114 import DRIVER_ATTRIBUTES
from V116.f1_simplified_engine_inputs_v116 import load_driver_profiles_v116

SCENARIOS = (
    {
        "name": "rythme_normal",
        "lap": 10, "race_laps": 58, "position": 5,
        "gap_ahead_s": 1.2, "gap_behind_s": 2.0,
        "rubber_remaining_percent": 75.0, "tyre_temperature_c": 92.0,
        "tyre_cliff_active": False, "engineer_window_remaining_percent": 70.0,
        "rain_intensity": 0.0, "recommended_compound": "Medium",
        "current_compound": "Medium", "fuel_margin_laps": 30.0,
        "safety_car": False,
    },
    {
        "name": "attaque_opportunite",
        "lap": 24, "race_laps": 58, "position": 4,
        "gap_ahead_s": 0.45, "gap_behind_s": 1.8,
        "rubber_remaining_percent": 58.0, "tyre_temperature_c": 98.0,
        "tyre_cliff_active": False, "engineer_window_remaining_percent": 40.0,
        "rain_intensity": 0.0, "recommended_compound": "Medium",
        "current_compound": "Medium", "fuel_margin_laps": 18.0,
        "safety_car": False,
    },
    {
        "name": "protection_pneus",
        "lap": 42, "race_laps": 58, "position": 3,
        "gap_ahead_s": 4.0, "gap_behind_s": 0.7,
        "rubber_remaining_percent": 22.0, "tyre_temperature_c": 108.0,
        "tyre_cliff_active": True, "engineer_window_remaining_percent": 15.0,
        "rain_intensity": 0.0, "recommended_compound": "Hard",
        "current_compound": "Medium", "fuel_margin_laps": 8.0,
        "safety_car": False,
    },
    {
        "name": "fin_de_course_sous_pression",
        "lap": 55, "race_laps": 58, "position": 2,
        "gap_ahead_s": 0.6, "gap_behind_s": 0.35,
        "rubber_remaining_percent": 38.0, "tyre_temperature_c": 101.0,
        "tyre_cliff_active": False, "engineer_window_remaining_percent": 5.0,
        "rain_intensity": 0.0, "recommended_compound": "Hard",
        "current_compound": "Hard", "fuel_margin_laps": 2.5,
        "safety_car": False,
    },
)


def build_ferrari_driver_response_comparison_v150() -> dict[str, Any]:
    from f1_driver_ai_v51 import RaceSituationV51, decide_driver_action_v51

    roster = load_driver_profiles_v116()
    ferrari = [p for p in roster if p.team == "Ferrari"]
    if len(ferrari) != 3:
        raise ValueError(f"Expected exactly three Ferrari drivers, found {len(ferrari)}")

    drivers = []
    for profile in ferrari:
        drivers.append({
            "driver": profile.driver,
            "team": profile.team,
            "attributes": {key: int(getattr(profile, key)) for key in DRIVER_ATTRIBUTES},
        })

    outcomes = []
    for scenario in SCENARIOS:
        situation = RaceSituationV51(**{
            key: value for key, value in scenario.items() if key != "name"
        })
        responses = []
        for profile in ferrari:
            decision = decide_driver_action_v51(profile, situation)
            responses.append({
                "driver": profile.driver,
                "driving_mode": decision.driving_mode,
                "pit_recommendation": decision.pit_recommendation,
                "explanation": list(decision.explanation),
            })
        outcomes.append({"scenario": scenario["name"], "responses": responses})

    return {
        "version": "V150",
        "grand_prix": "Australia — Albert Park",
        "team": "Ferrari",
        "driver_profiles": drivers,
        "identical_situations": [dict(row) for row in SCENARIOS],
        "decision_responses": outcomes,
        "controlled_variables": [
            "same Ferrari car and engine",
            "same neutral base lap time",
            "same setup",
            "same tyres, wear, temperature, fuel margin and track situation within each scenario",
        ],
        "measured_driver_effect": "V51 decision response only: driving mode and pit recommendation.",
        "chronometric_conversion": {
            "available": False,
            "reason": (
                "V86 passes tyre_management into V40 as driver_tire_score, but V40/V41 "
                "physical coefficients are documented as exploratory, not approved for "
                "a validated seconds-per-rating conversion. V51 decision changes also "
                "alter tyre mode, whose time impact depends on the evolving tyre state."
            ),
            "no_seconds_difference_claimed": True,
        },
        "production_changes": False,
    }


__all__ = ["build_ferrari_driver_response_comparison_v150"]
