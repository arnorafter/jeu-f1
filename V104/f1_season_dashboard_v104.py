"""V104 — deterministic, UI-ready season dashboard projection from V103.

The projection contains only official classifications, championship totals and
Safety Car event summaries. It deliberately excludes internal mutable physics
state and does not change sporting calculations.
"""
from __future__ import annotations

import json
from typing import Any

from f1_safety_car_season_v103 import SeasonResultV103


def build_season_dashboard_v104(season: SeasonResultV103) -> dict[str, Any]:
    """Build a stable JSON-compatible dashboard payload from a V103 season."""
    if season.championship.completed_grands_prix != len(season.classified_races):
        raise ValueError("V104 season race count does not match championship")
    if len(season.safety_car_transitions) != len(season.classified_races):
        raise ValueError("V104 Safety Car transition groups do not match race count")

    rounds = []
    for index, classified in enumerate(season.classified_races):
        race = classified.race.result
        transitions = season.safety_car_transitions[index]
        rounds.append({
            "grand_prix": classified.race.gp,
            "classification": [
                {
                    "position": row.position,
                    "car_id": row.car_id,
                    "driver": row.driver,
                    "team": row.team,
                    "elapsed_s": row.elapsed_s,
                    "points": row.points,
                    "tied_positions": list(row.tied_positions),
                }
                for row in classified.classification
            ],
            "pit_stops": len(race.pit_events),
            "safety_car_laps": sorted({
                row.lap for row in race.physics_ledger if row.safety_car
            }),
            "safety_car_transitions": [
                {"lap": item.lap, "action": item.action, "active": item.active}
                for item in transitions
            ],
            "historical_reference": (
                season.historical_references[index]
                if index < len(season.historical_references) else None
            ),
        })

    drivers = [
        {
            "rank": row.rank, "driver": row.driver, "team": row.team,
            "points": row.points, "race_starts": row.race_starts,
        }
        for row in season.championship.drivers
    ]
    teams = [
        {
            "rank": row.rank, "team": row.team,
            "points": row.points, "race_starts": row.race_starts,
        }
        for row in season.championship.teams
    ]

    payload = {
        "schema_version": 1,
        "completed_grands_prix": season.championship.completed_grands_prix,
        "grand_prix_order": list(season.championship.grand_prix),
        "rounds": rounds,
        "driver_championship": drivers,
        "team_championship": teams,
        "points_totals": {
            "drivers": round(sum(row["points"] for row in drivers), 6),
            "teams": round(sum(row["points"] for row in teams), 6),
        },
        "historical_reference_policy": "Descriptive OpenF1 2024 evidence only; never overrides validated game physics, strategy or coefficients.",
        "rounds_with_historical_reference": sum(
            index < len(season.historical_references)
            and season.historical_references[index] is not None
            and season.historical_references[index].get("status") == "historical_reference_available"
            for index in range(len(rounds))
        ),
        "safety_car_summary": {
            "rounds_with_safety_car": sum(bool(row["safety_car_laps"]) for row in rounds),
            "total_active_laps": sum(len(row["safety_car_laps"]) for row in rounds),
            "total_transitions": sum(len(row["safety_car_transitions"]) for row in rounds),
        },
    }
    # Enforce the exact contract now, rather than discovering bad values in UI.
    json.dumps(payload, allow_nan=False, sort_keys=True)
    return payload


def serialize_season_dashboard_v104(season: SeasonResultV103) -> str:
    """Return canonical compact JSON suitable for a UI/API response."""
    return json.dumps(
        build_season_dashboard_v104(season),
        ensure_ascii=False,
        allow_nan=False,
        sort_keys=True,
        separators=(",", ":"),
    )


__all__ = ["build_season_dashboard_v104", "serialize_season_dashboard_v104"]
