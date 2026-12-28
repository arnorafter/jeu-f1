"""V119 explicit-input execution path for a complete 18-GP season."""
from __future__ import annotations

import json
from copy import deepcopy
from pathlib import Path
from typing import Any

from V117.f1_season_plan_builder_v117 import build_season_plans_v117
from f1_season_runner_v110 import run_and_publish_season_v110
from V114.f1_new_game_setup_v114 import OFFICIAL_GPS
from V282.tactical_profile_source_audit_v282 import apply_tactical_fuel_to_plans_v282
from V290.openf1_race_weather_source_v290 import bind_openf1_weather_v290
from V293.f1_generated_weather_v293 import bind_generated_weather_v293
from V291.openf1_pit_lane_source_v291 import bind_openf1_pit_lane_transit_v291
from V294.openf1_pit_lane_pool_v294 import bind_openf1_pit_lane_pool_v294


def prepare_season_plans_v119(
    payload: Any, *, opponent_tyre_strategy_provider=None, weather_provider=None, pit_lane_provider=None, pit_lane_pool_provider=None
) -> tuple[tuple, dict[str, Any]]:
    """Build validated 18-GP plans; inject rival tyre policy only when supplied."""
    if not isinstance(payload, dict):
        raise ValueError("V119 requires a JSON object payload")
    prepared_payload = deepcopy(payload)
    # Explicit OpenF1 observations take precedence; V293 fills only weather
    # pairs that remain absent, keeping gameplay independent of external feeds.
    prepared_payload = bind_openf1_weather_v290(
        prepared_payload, weather_provider=weather_provider
    )
    prepared_payload = bind_generated_weather_v293(prepared_payload)
    prepared_payload = bind_openf1_pit_lane_pool_v294(
        prepared_payload, pit_lane_provider=pit_lane_pool_provider
    )
    prepared_payload = bind_openf1_pit_lane_transit_v291(
        prepared_payload, pit_lane_provider=pit_lane_provider, allow_auto_resolve=False
    )
    driver_inputs = prepared_payload.get("drivers")
    if not isinstance(driver_inputs, list) or len(driver_inputs) != 18:
        raise ValueError("V119 requires the explicit 18-driver roster before fuel planning")
    missing_fuel_drivers = set()
    for item in driver_inputs:
        if not isinstance(item, dict):
            raise ValueError("V119 driver input must be an object")
        if "initial_fuel_kg" not in item:
            name = item.get("driver")
            if not isinstance(name, str) or not name.strip():
                raise ValueError("V119 missing-fuel driver requires an explicit driver name")
            missing_fuel_drivers.add(name)
            item["initial_fuel_kg"] = 0.1

    opponent_ai_summary = None
    tyre_strategy_summary = None
    use_opponent_ai = (
        prepared_payload.get("opponent_ai_enabled") is True
        or "player_setups_by_gp" in prepared_payload
    )
    if use_opponent_ai:
        from V257.opponent_ai_season_binding_v257 import prepare_opponent_ai_season_v257
        plans, opponent_ai = prepare_opponent_ai_season_v257(prepared_payload)
        opponent_ai_summary = {
            key: value for key, value in opponent_ai.items()
            if key != "practice_by_gp"
        }
    else:
        plans = build_season_plans_v117(prepared_payload)

    if "player_tyre_strategies_by_gp" in prepared_payload:
        if not use_opponent_ai:
            raise ValueError(
                "V119 tyre strategies require the complete player setup payload "
                "and five-team V257 preparation"
            )
        if opponent_tyre_strategy_provider is None:
            raise ValueError(
                "V119 tyre strategies require an explicit rival tyre-strategy provider; "
                "no AI pit laps or compounds are fabricated"
            )
        from V286.prepared_tyre_strategy_binding_v286 import bind_prepared_tyre_strategies_v286
        try:
            plans, tyre_strategy_summary = bind_prepared_tyre_strategies_v286(
                plans,
                prepared_payload.get("player_team"),
                prepared_payload["player_tyre_strategies_by_gp"],
                opponent_tyre_strategy_provider,
                seed=prepared_payload.get(
                    "opponent_tyre_strategy_seed",
                    prepared_payload.get("opponent_ai_seed", 20261228),
                ),
                replace_existing_pit_plans=True,
            )
        except ValueError as error:
            raise ValueError(f"V119 tyre strategy preparation failed: {error}") from error

    if tuple(plan.gp for plan in plans) != OFFICIAL_GPS or len(plans) != 18:
        raise ValueError("V119 requires the complete validated 18-GP calendar")
    if missing_fuel_drivers:
        plans = apply_tactical_fuel_to_plans_v282(plans, missing_fuel_drivers)
    return plans, {
        "opponent_ai": opponent_ai_summary,
        "tyre_strategy": tyre_strategy_summary,
        "fuel_calculated_driver_count": len(missing_fuel_drivers),
        "fuel_rule": "V40 Performance burn adjusted by V51 tactics, plus two reserve laps",
        "openf1_source_errors": list(prepared_payload.get("openf1_source_errors", [])),
    }


def launch_season_v119(
    payload: Any,
    destination: str | Path,
    *,
    opponent_tyre_strategy_provider=None,
    weather_provider=None,
    pit_lane_provider=None,
    pit_lane_pool_provider=None,
    plan_adjuster=None,
) -> dict[str, Any]:
    """Run all 18 supplied plans; optionally adapt future rounds from completed results."""
    if not isinstance(payload, dict):
        raise ValueError("V119 requires a JSON object payload")
    target = Path(destination)
    if target.exists():
        raise FileExistsError(
            "An active season dashboard already exists; archive it explicitly before launching another season"
        )
    plans, preparation = prepare_season_plans_v119(
        payload, opponent_tyre_strategy_provider=opponent_tyre_strategy_provider,
        weather_provider=weather_provider,
        pit_lane_provider=pit_lane_provider,
        pit_lane_pool_provider=pit_lane_pool_provider,
    )
    published = run_and_publish_season_v110(
        plans, target, plan_adjuster=plan_adjuster
    )
    result = json.loads(published.dashboard_path.read_text(encoding="utf-8"))
    if result.get("completed_grands_prix") != 18 or result.get("grand_prix_order") != list(OFFICIAL_GPS):
        raise RuntimeError("V119 season export did not contain all 18 validated rounds")
    return {
        "status": "completed",
        "simulation_started": True,
        "completed_grands_prix": 18,
        "driver_count": 18,
        "grand_prix_order": list(OFFICIAL_GPS),
        "dashboard": result,
        "opponent_ai": preparation["opponent_ai"],
        "tyre_strategy": preparation["tyre_strategy"],
        "fuel_calculated_driver_count": preparation["fuel_calculated_driver_count"],
        "fuel_rule": preparation["fuel_rule"],
        "openf1_source_errors": preparation["openf1_source_errors"],
        "message": "The 18 explicitly configured Grand Prix have been simulated and published.",
    }


__all__ = ["prepare_season_plans_v119", "launch_season_v119"]
