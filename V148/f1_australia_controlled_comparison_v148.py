"""V148 — Australia controlled comparison scaffold.

This research-only module validates the frozen V120 vehicle delta against one
identical neutral baseline. It deliberately does not invent a sector split for
engine/chassis gains or a seconds conversion for driver/settings attributes.
"""
from __future__ import annotations

from typing import Any

from V114.f1_new_game_setup_v114 import load_official_roster_v114
from V120.f1_car_potential_generator_v120 import (
    calculate_team_gp_car_potential_v120,
    get_gp_car_potential_v120,
)
from V132.f1_detailed_portion_chrono_v132 import (
    calculate_detailed_circuit_base_chrono_v132,
)

GP = "Australia"
PAIR = ("Ferrari", "Benetton")
DRIVER_TEAM = "Ferrari"
DRIVER_ATTRIBUTES = (
    "setup", "overtaking", "defense", "qualifying", "risk",
    "tyre_management", "fast_corner", "slow_corner", "tactics",
    "pressure", "dry", "wet",
)


def build_australia_controlled_comparison_v148() -> dict[str, Any]:
    """Build auditable baseline, frozen car deltas and driver-profile inputs."""
    base = calculate_detailed_circuit_base_chrono_v132(GP)
    potentials = get_gp_car_potential_v120(GP)
    rows = []
    for team in potentials:
        value = calculate_team_gp_car_potential_v120(team, GP)
        rows.append({
            "team": team,
            "engine": value["engine_supplier"],
            "engine_gain_s_per_lap": value["engine_gain_s_per_lap"],
            "chassis_gain_s_per_lap": value["chassis_gain_s_per_lap"],
            "car_gain_s_per_lap": value["car_gain_s_per_lap"],
            "chrono_after_car_s": base["base_chrono_s"] - value["car_gain_s_per_lap"],
        })
    rows.sort(key=lambda row: row["car_gain_s_per_lap"], reverse=True)

    first, second = PAIR
    a, b = potentials[first], potentials[second]
    delta = a["car_gain_s_per_lap"] - b["car_gain_s_per_lap"]
    roster = load_official_roster_v114()
    drivers = []
    for profile in roster:
        if profile["team"] == DRIVER_TEAM:
            drivers.append({
                "driver": profile["driver"],
                "team": profile["team"],
                "attributes": {key: int(profile[key]) for key in DRIVER_ATTRIBUTES},
            })

    return {
        "version": "V148",
        "grand_prix": GP,
        "base": {
            "base_chrono_s": base["base_chrono_s"],
            "sector_times_s": base["segment_times_s"],
            "sector_distances_m": base["segment_distance_m"],
            "sector_speed_reference_kmh": base["segment_speed_reference_kmh"],
            "sector_status": base["status"],
        },
        "vehicle_matrix": rows,
        "controlled_pair": {
            "teams": [first, second],
            "same_neutral_base_chrono_s": base["base_chrono_s"],
            "same_driver_and_setup_assumption": True,
            "first_car_gain_s_per_lap": a["car_gain_s_per_lap"],
            "second_car_gain_s_per_lap": b["car_gain_s_per_lap"],
            "first_vs_second_delta_s_per_lap": delta,
            "ten_lap_projected_delta_s": delta * 10,
            "engine_chassis_only": True,
            "sector_attribution_available": False,
        },
        "driver_profile_inputs": {
            "team": DRIVER_TEAM,
            "drivers": drivers,
            "seconds_conversion_available": False,
            "reason": "The approved V120/V132 chronometer has no validated driver-attribute-to-seconds adapter.",
        },
        "ten_lap_six_driver_reference": {
            "available": False,
            "reason": (
                "The committed Australia OpenF1 reference archive currently contains one selected "
                "qualifying lap per each of six drivers, not ten laps per driver. V147 uses these "
                "six laps for telemetry/portion analysis only."
            ),
            "available_reference_drivers": [1, 55, 11, 16, 4, 81],
            "must_not_synthesize_repeated_laps": True,
        },
        "guardrails": {
            "settings_applied": False,
            "driver_seconds_effect_applied": False,
            "frozen_coefficients_changed": False,
            "production_physics_changed": False,
            "simulation_claimed": False,
        },
    }


__all__ = ["build_australia_controlled_comparison_v148"]
