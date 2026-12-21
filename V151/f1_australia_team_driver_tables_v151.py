"""V151 — Australia team chrono matrix and official-driver comparison.

Research-only. Six team chronos use frozen V120 and detailed V132 base.
Driver identity is joined from the official V53 roster. No unapproved
driver-rating-to-seconds conversion is introduced.
"""
from __future__ import annotations

from typing import Any

from V114.f1_new_game_setup_v114 import OFFICIAL_TEAMS, load_official_roster_v114
from V132.f1_detailed_portion_chrono_v132 import (
    calculate_detailed_circuit_base_chrono_v132,
    calculate_team_car_chrono_v132,
)

GP = "Australia"


def build_australia_team_driver_tables_v151() -> dict[str, Any]:
    base = calculate_detailed_circuit_base_chrono_v132(GP)
    roster = load_official_roster_v114()
    team_chronos = []
    representative_drivers = []
    for team in OFFICIAL_TEAMS:
        car = calculate_team_car_chrono_v132(team, GP)
        drivers = [row for row in roster if row["team"] == team]
        if len(drivers) != 3:
            raise ValueError(f"Expected three official drivers for {team}")
        # First official roster entry is a display representative only;
        # the car chrono is identical for all three until a driver-time
        # conversion is approved.
        representative = drivers[0]
        team_chronos.append({
            "team": team,
            "driver_display": representative["driver"],
            "engine": car["team"],
            "engine_supplier": car.get("engine_supplier"),
            "base_chrono_s": base["base_chrono_s"],
            "engine_gain_s_per_lap": car["engine_gain_s_per_lap"],
            "chassis_gain_s_per_lap": car["chassis_gain_s_per_lap"],
            "car_gain_s_per_lap": car["car_gain_s_per_lap"],
            "car_chrono_s": car["chrono_after_car_s"],
            "ten_lap_car_chrono_s": car["chrono_after_car_s"] * 10,
            "driver_chrono_delta_s": None,
        })
        representative_drivers.append({
            "team": team,
            "driver": representative["driver"],
            "attributes": {key: int(representative[key]) for key in (
                "setup", "overtaking", "defense", "qualifying", "risk",
                "tyre_management", "fast_corner", "slow_corner", "tactics",
                "pressure", "dry", "wet",
            )},
        })

    ferrari_drivers = [
        {
            "team": row["team"],
            "driver": row["driver"],
            "attributes": {key: int(row[key]) for key in (
                "setup", "overtaking", "defense", "qualifying", "risk",
                "tyre_management", "fast_corner", "slow_corner", "tactics",
                "pressure", "dry", "wet",
            )},
            "same_car_chrono_s": next(
                item["car_chrono_s"] for item in team_chronos
                if item["team"] == "Ferrari"
            ),
            "driver_chrono_delta_s": None,
        }
        for row in roster if row["team"] == "Ferrari"
    ]
    return {
        "version": "V151",
        "grand_prix": "Australia — Albert Park",
        "base_chrono_s": base["base_chrono_s"],
        "segment_times_s": base["segment_times_s"],
        "segment_status": base["status"],
        "six_team_chronos": sorted(team_chronos, key=lambda row: row["car_chrono_s"]),
        "six_team_representative_drivers": representative_drivers,
        "same_team_driver_comparison": {
            "team": "Ferrari",
            "drivers": ferrari_drivers,
            "same_car_same_settings_same_conditions": True,
            "driver_time_effect_available": False,
            "reason": "No approved conversion from the 12 official driver ratings to seconds per lap exists yet. The same Ferrari car chrono is therefore shown for all three; their 12 ratings remain distinct and V51 decision behaviour is tested separately in V150.",
        },
        "method": "V132 detailed Australia base + frozen V120 engine/chassis only",
        "not_applied": ["driver seconds effect", "settings", "tyres", "fuel", "weather", "traffic", "strategy", "reliability"],
        "production_changes": False,
    }


__all__ = ["build_australia_team_driver_tables_v151"]
