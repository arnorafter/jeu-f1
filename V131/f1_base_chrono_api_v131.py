"""V131 — read-only API payload builder for V130 base and car chronos."""
from __future__ import annotations

from typing import Any

from V114.f1_new_game_setup_v114 import OFFICIAL_GPS, OFFICIAL_TEAMS
from V130.f1_circuit_base_chrono_v130 import (
    build_base_chrono_matrix_v130,
    calculate_circuit_base_chrono_v130,
    calculate_team_car_chrono_v130,
    load_base_chrono_reference_v130,
)


def build_base_chrono_api_payload_v131(*, gp: str | None = None, team: str | None = None) -> dict[str, Any]:
    """Build read-only base or team/car chrono response without starting a simulation."""
    data = load_base_chrono_reference_v130()
    if team and team not in OFFICIAL_TEAMS:
        raise ValueError(f"Unknown team: {team}")
    if team and not gp:
        return {
            "api_version": "V131",
            "scope": "base_plus_v120_engine_chassis_only",
            "simulation_started": False,
            "kind": "selected_team_season",
            "team": team,
            "covered_circuit_count": len(data["circuits"]),
            "missing_circuits": list(data.get("missing_circuits", [])),
            "results": [calculate_team_car_chrono_v130(team, name) for name in OFFICIAL_GPS],
        }
    if gp:
        if gp not in data["circuits"]:
            if gp in data.get("missing_circuits", []):
                raise ValueError(f"No 2024 qualifying anchor is available for {gp}")
            raise ValueError(f"Unknown Grand Prix: {gp}")
        if team:
            return {
                "api_version": "V131",
                "scope": "base_plus_v120_engine_chassis_only",
                "simulation_started": False,
                "kind": "selected_team",
                "result": calculate_team_car_chrono_v130(team, gp),
            }
        base = calculate_circuit_base_chrono_v130(gp)
        return {
            "api_version": "V131",
            "scope": "base_plus_v120_engine_chassis_only",
            "simulation_started": False,
            "kind": "all_teams_for_gp",
            "base": base,
            "results": [calculate_team_car_chrono_v130(name, gp) for name in OFFICIAL_TEAMS],
        }
    return {
        "api_version": "V131",
        "scope": "neutral_circuit_base_only",
        "simulation_started": False,
        "kind": "all_covered_circuits",
        "covered_circuit_count": len(data["circuits"]),
        "missing_circuits": list(data.get("missing_circuits", [])),
        "results": list(build_base_chrono_matrix_v130()),
    }


__all__ = ["build_base_chrono_api_payload_v131"]
