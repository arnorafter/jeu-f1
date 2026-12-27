"""V133 — read-only API payload builder for detailed V132 base chronos."""
from __future__ import annotations

from typing import Any

from V114.f1_new_game_setup_v114 import OFFICIAL_GPS, OFFICIAL_TEAMS
from V132.f1_detailed_portion_chrono_v132 import (
    build_detailed_base_chrono_matrix_v132,
    calculate_detailed_circuit_base_chrono_v132,
    calculate_team_car_chrono_v132,
    load_detailed_portion_geometry_v132,
)


def build_detailed_base_chrono_api_payload_v133(*, gp: str | None = None, team: str | None = None) -> dict[str, Any]:
    """Build read-only chrono/geometry coverage for all 18 GPs; never starts a simulation."""
    geometry = load_detailed_portion_geometry_v132()
    if team and team not in OFFICIAL_TEAMS:
        raise ValueError(f"Unknown team: {team}")
    if gp and gp not in OFFICIAL_GPS:
        raise ValueError(f"Unknown Grand Prix: {gp}")
    if gp:
        base = calculate_detailed_circuit_base_chrono_v132(gp)
        rows = [calculate_team_car_chrono_v132(name, gp) for name in OFFICIAL_TEAMS]
        if team:
            return {
                "api_version": "V133",
                "scope": "detailed_portion_base_plus_frozen_v120_car_only",
                "simulation_started": False,
                "kind": "selected_team",
                "team": team,
                "result": calculate_team_car_chrono_v132(team, gp),
            }
        return {
            "api_version": "V133",
            "scope": "detailed_portion_base_plus_frozen_v120_car_only",
            "simulation_started": False,
            "kind": "all_teams_for_gp",
            "base": base,
            "results": rows,
        }
    if team:
        rows = [calculate_team_car_chrono_v132(team, name) for name in OFFICIAL_GPS]
        return {
            "api_version": "V133",
            "scope": "detailed_portion_base_plus_frozen_v120_car_only",
            "simulation_started": False,
            "kind": "selected_team_season",
            "team": team,
            "portion_count": geometry["portion_count"],
            "official_circuit_count": len(OFFICIAL_GPS),
            "covered_circuit_count": len(rows),
            "anchored_circuit_count": sum(row["base_chrono_available"] for row in rows),
            "unanchored_circuit_count": sum(not row["base_chrono_available"] for row in rows),
            "missing_2024_anchors": [row["gp"] for row in rows if row.get("anchor_source_year") != 2024],
            "non_2024_anchor_circuits": [row["gp"] for row in rows if row.get("anchor_source_year") != 2024],
            "results": rows,
        }
    rows = list(build_detailed_base_chrono_matrix_v132())
    return {
        "api_version": "V133",
        "scope": "detailed_portion_neutral_base_only",
        "simulation_started": False,
        "kind": "all_official_circuits",
        "portion_count": geometry["portion_count"],
        "official_circuit_count": len(OFFICIAL_GPS),
        "covered_circuit_count": len(rows),
        "anchored_circuit_count": sum(row["base_chrono_s"] is not None for row in rows),
        "unanchored_circuit_count": sum(row["base_chrono_s"] is None for row in rows),
        "missing_2024_anchors": [row["gp"] for row in rows if row.get("anchor_source_year") != 2024],
        "non_2024_anchor_circuits": [row["gp"] for row in rows if row.get("anchor_source_year") != 2024],
        "results": rows,
    }

__all__ = ["build_detailed_base_chrono_api_payload_v133"]
