"""V285 — validate the human team's explicit dry-race tyre strategies.

This endpoint validates only player-entered choices. It does not generate rival
AI decisions, weather, pit-lane loss, tyre degradation or pit timing.
"""
from __future__ import annotations

from collections.abc import Mapping
from typing import Any

from V114.f1_new_game_setup_v114 import OFFICIAL_GPS, OFFICIAL_TEAMS, load_official_roster_v114
from V272.official_race_distance_reference_v272 import get_official_race_distance_v272
from V284.tyre_strategy_binding_v284 import (
    TyreStrategyBindingError, validate_driver_tyre_strategy_v284,
)

VERSION = "V285"


class PlayerTyreStrategyDraftError(ValueError):
    """Invalid or incomplete player tyre strategy draft."""


def validate_player_tyre_strategies_v285(
    player_team: str, strategies_by_gp: Any
) -> dict[str, Any]:
    """Validate all 54 player driver/GP strategies without starting a race."""
    if player_team not in OFFICIAL_TEAMS:
        raise PlayerTyreStrategyDraftError("Choose one of the six official player teams")
    if not isinstance(strategies_by_gp, Mapping) or set(strategies_by_gp) != set(OFFICIAL_GPS):
        raise PlayerTyreStrategyDraftError("Provide explicit tyre strategies for all 18 Grand Prix")

    roster = load_official_roster_v114()
    drivers = tuple(row["driver"] for row in roster if row["team"] == player_team)
    if len(drivers) != 3:
        raise PlayerTyreStrategyDraftError("The selected team must contain exactly three official drivers")

    checked_by_gp: dict[str, dict[str, dict[str, Any]]] = {}
    total_stops = 0
    for gp in OFFICIAL_GPS:
        gp_rows = strategies_by_gp[gp]
        if not isinstance(gp_rows, Mapping) or set(gp_rows) != set(drivers):
            raise PlayerTyreStrategyDraftError(
                f"{gp}: provide a complete strategy for exactly the three drivers of {player_team}"
            )
        race_laps = get_official_race_distance_v272(gp)["race_laps"]
        checked_by_gp[gp] = {}
        for driver in drivers:
            try:
                checked = validate_driver_tyre_strategy_v284(
                    gp, driver, gp_rows[driver], race_laps
                )
            except TyreStrategyBindingError as error:
                raise PlayerTyreStrategyDraftError(str(error)) from error
            checked_by_gp[gp][driver] = checked
            total_stops += len(checked["pit_stops"])

    return {
        "version": VERSION,
        "status": "validated_not_started",
        "simulation_started": False,
        "player_team": player_team,
        "grand_prix_count": len(OFFICIAL_GPS),
        "driver_count": len(drivers),
        "validated_driver_gp_strategies": len(OFFICIAL_GPS) * len(drivers),
        "explicit_pit_stops": total_stops,
        "all_strategies_use_two_slick_compounds": True,
        "race_inventory_limit_enforced": "maximum four slick sets in race; two reserved for practice",
        "race_laps_source": "V272 official race-distance reference",
        "weather_or_pit_lane_loss_invented": False,
        "ai_strategies_generated": False,
        "strategies_by_gp": checked_by_gp,
        "message": "Les 54 stratégies explicites du joueur sont valides. Aucune simulation n'a été lancée ; les stratégies des cinq IA restent à raccorder.",
    }


__all__ = ["VERSION", "PlayerTyreStrategyDraftError", "validate_player_tyre_strategies_v285"]
