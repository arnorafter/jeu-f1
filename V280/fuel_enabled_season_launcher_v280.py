"""V280 — application season launcher with the simple V279 fuel rule."""
from __future__ import annotations
import json
from copy import deepcopy
from pathlib import Path
from typing import Any
from V110.f1_season_runner_v110 import run_and_publish_season_v110
from V114.f1_new_game_setup_v114 import OFFICIAL_GPS
from V117.f1_season_plan_builder_v117 import build_season_plans_v117
from V279.simple_fuel_season_v279 import apply_simple_race_fuel_v279

def _prepare_deferred_fuel_payload_v280(payload: dict[str, Any]) -> dict[str, Any]:
    """Build V117 cars with a construction-only minimum; V279 replaces it before simulation."""
    prepared = deepcopy(payload)
    drivers = prepared.get("drivers")
    if not isinstance(drivers, list) or len(drivers) != 18:
        raise ValueError("V280 requires the explicit 18-driver roster before fuel planning")
    for item in drivers:
        if not isinstance(item, dict):
            raise ValueError("V280 driver input must be an object")
        item["initial_fuel_kg"] = 0.1
    return prepared


def launch_season_v280(payload: Any, destination: str | Path) -> dict[str, Any]:
    """Build, fuel, simulate and publish a complete 18-GP season."""
    if not isinstance(payload, dict):
        raise ValueError("V280 requires a complete season input object")
    prepared_payload = _prepare_deferred_fuel_payload_v280(payload)
    target = Path(destination)
    if target.exists():
        raise FileExistsError("An active season dashboard already exists; archive it explicitly before launching another season")
    opponent_ai_summary = None
    if prepared_payload.get("opponent_ai_enabled") is True:
        from V257.opponent_ai_season_binding_v257 import prepare_opponent_ai_season_v257
        plans, opponent_ai = prepare_opponent_ai_season_v257(prepared_payload)
        opponent_ai_summary = {key: value for key, value in opponent_ai.items() if key != "practice_by_gp"}
    else:
        plans = build_season_plans_v117(prepared_payload)
    if tuple(plan.gp for plan in plans) != OFFICIAL_GPS or len(plans) != 18:
        raise ValueError("V280 requires the complete validated 18-GP calendar")
    fuelled_plans = apply_simple_race_fuel_v279(plans)
    for plan in fuelled_plans:
        if any(car.initial_fuel_kg <= 0.1 for car in plan.cars):
            raise RuntimeError(f"V280 deferred fuel was not replaced before simulation for {plan.gp}")
    published = run_and_publish_season_v110(fuelled_plans, target)
    result = json.loads(published.dashboard_path.read_text(encoding="utf-8"))
    if (result.get("completed_grands_prix") != 18
        or result.get("grand_prix_order") != list(OFFICIAL_GPS)
        or len(result.get("rounds", [])) != 18
        or any(len(round_result.get("classification", [])) != 18 for round_result in result.get("rounds", []))):
        raise RuntimeError("V280 season export did not contain all 18 complete classifications")
    return {
        "status": "completed", "simulation_started": True,
        "completed_grands_prix": 18, "driver_count": 18,
        "grand_prix_order": list(OFFICIAL_GPS), "dashboard": result,
        "opponent_ai": opponent_ai_summary,
        "fuel_rule": "(race laps + 2) x maximum theoretical burn per lap",
        "fuel_applied_before_simulation": True,
        "construction_placeholder_used_only_in_memory": True,
        "message": "All 18 Grand Prix were simulated and published with the conservative two-lap fuel reserve.",
    }

__all__ = ["launch_season_v280"]
