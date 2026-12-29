"""V133 — read-only API payload builder for detailed V132 base chronos."""
from __future__ import annotations

from typing import Any

from V114.f1_new_game_setup_v114 import OFFICIAL_TEAMS
from V132.f1_detailed_portion_chrono_v132 import (
    build_detailed_base_chrono_matrix_v132,
    calculate_detailed_circuit_base_chrono_v132,
    calculate_team_car_chrono_v132,
    load_detailed_portion_geometry_v132,
)


def _build_detailed_base_chrono_api_payload_v133_raw(*, gp: str | None = None, team: str | None = None) -> dict[str, Any]:
    """Build read-only detailed chrono results; never launches a simulation."""
    geometry = load_detailed_portion_geometry_v132()
    if team and team not in OFFICIAL_TEAMS:
        raise ValueError(f"Unknown team: {team}")
    if team and not gp:
        from V114.f1_new_game_setup_v114 import OFFICIAL_GPS
        from V130.f1_circuit_base_chrono_v130 import load_base_chrono_reference_v130
        refs = load_base_chrono_reference_v130()
        rows = [
            calculate_team_car_chrono_v132(team, name)
            for name in OFFICIAL_GPS
        ]
        return {
            "api_version": "V133",
            "scope": "detailed_portion_base_plus_frozen_v120_car_only",
            "simulation_started": False,
            "kind": "selected_team_season",
            "team": team,
            "portion_count": geometry["portion_count"],
            "covered_circuit_count": len(rows),
            "missing_2024_anchors": [],
            "supplemental_historical_anchors": {"Hockenheim": 2018, "Nürburgring": 2020},
            "results": rows,
        }
    if gp:
        if gp not in geometry["portions_by_gp"]:
            raise ValueError(f"Unknown Grand Prix: {gp}")
        from V130.f1_circuit_base_chrono_v130 import load_base_chrono_reference_v130
        refs = load_base_chrono_reference_v130()
        if gp not in refs["circuits"]:
            raise ValueError(f"No approved qualifying anchor is available for {gp}")
        if team:
            return {
                "api_version": "V133",
                "scope": "detailed_portion_base_plus_frozen_v120_car_only",
                "simulation_started": False,
                "kind": "selected_team",
                "result": calculate_team_car_chrono_v132(team, gp),
            }
        base = calculate_detailed_circuit_base_chrono_v132(gp)
        return {
            "api_version": "V133",
            "scope": "detailed_portion_base_plus_frozen_v120_car_only",
            "simulation_started": False,
            "kind": "all_teams_for_gp",
            "base": base,
            "results": [calculate_team_car_chrono_v132(name, gp) for name in OFFICIAL_TEAMS],
        }
    rows = build_detailed_base_chrono_matrix_v132()
    from V130.f1_circuit_base_chrono_v130 import load_base_chrono_reference_v130
    refs = load_base_chrono_reference_v130()
    return {
        "api_version": "V133",
        "scope": "detailed_portion_neutral_base_only",
        "simulation_started": False,
        "kind": "all_covered_circuits",
        "portion_count": geometry["portion_count"],
        "covered_circuit_count": len(rows),
        "missing_2024_anchors": [],
            "supplemental_historical_anchors": {"Hockenheim": 2018, "Nürburgring": 2020},
        "results": list(rows),
    }


def build_detailed_base_chrono_api_payload_v133(*, gp: str | None = None, team: str | None = None) -> dict[str, Any]:
    """Build the existing V133 payload and attach the frozen V329 circuit decision."""
    from V330.f1_final_circuit_integration_v330 import attach_circuit_decisions_v330
    return attach_circuit_decisions_v330(
        _build_detailed_base_chrono_api_payload_v133_raw(gp=gp, team=team)
    )


__all__ = ["build_detailed_base_chrono_api_payload_v133"]
