"""V297 — application-facing rainy-season launch using the real V119 preparation.

V119 remains the source of truth for roster, opponent AI, tyre-strategy binding
and tactical fuel. V292/V293 fill only absent weather inputs; V295 runs the
races, and V296 publishes the established V104 dashboard contract.
"""
from __future__ import annotations

from copy import deepcopy
from pathlib import Path
from typing import Any, Callable, Mapping

from V114.f1_new_game_setup_v114 import OFFICIAL_GPS
from V118.f1_new_game_readiness_v118 import build_new_game_readiness_v118
from V119.f1_season_launcher_v119 import prepare_season_plans_v119
from V293.season_weather_binding_v293 import build_season_plans_v293
from V296.rain_season_dashboard_v296 import publish_rain_enabled_season_v296


VERSION = "V297"


def _prepare_weather_without_changing_fuel(payload: dict[str, Any]) -> tuple[dict[str, Any], dict[str, Any]]:
    """Use V293 to fill only missing weather/seed inputs, preserving V119 fuel logic."""
    weather_payload = deepcopy(payload)
    for driver in weather_payload.get("drivers", []):
        if isinstance(driver, dict) and "initial_fuel_kg" not in driver:
            # Temporary builder-only placeholder. The original launch payload
            # remains untouched so V119 can still apply V282 tactical fuel.
            driver["initial_fuel_kg"] = 0.1

    weather_preparation = build_season_plans_v293(weather_payload)
    launch_payload = deepcopy(payload)
    prepared_rounds = weather_preparation["prepared_payload"]["rounds"]
    if not isinstance(launch_payload.get("rounds"), list) or len(launch_payload["rounds"]) != 18:
        raise ValueError("V297 requires the complete 18-round V119 input payload")
    for original, prepared in zip(launch_payload["rounds"], prepared_rounds):
        for field in ("seed", "air_temp_c", "track_temp_c"):
            if field in prepared:
                original[field] = prepared[field]
    return launch_payload, weather_preparation["weather_report"]


def launch_rain_enabled_season_v297(
    payload: Any,
    destination: str | Path,
    *,
    rain_intensity_by_gp: Mapping[str, float],
    rain_override: bool | None = None,
    opponent_tyre_strategy_provider=None,
    plan_adjuster: Callable | None = None,
) -> dict[str, Any]:
    """Prepare a real new-game payload through V119, simulate rain, publish V104.

    The optional plan_adjuster has the same between-round contract as V103:
    it sees only completed classifications and may change only starting slicks
    and pit plans. Existing physics, roster, Safety Car and historical reference
    fields remain protected by V295 validation.
    """
    if not isinstance(payload, dict):
        raise ValueError("V297 requires a JSON object payload")
    target = Path(destination)
    if target.exists():
        raise FileExistsError(
            "An active season dashboard already exists; archive it explicitly before launching another season"
        )

    readiness = build_new_game_readiness_v118()
    if readiness.get("ready_for_simulation") is not True:
        raise RuntimeError(
            "V297 launch blocked by the V118 readiness gate; "
            f"missing={readiness.get('missing_categories', [])}; "
            f"partial={readiness.get('partial_categories', [])}"
        )

    launch_payload, temperature_preparation = _prepare_weather_without_changing_fuel(payload)
    plans, preparation = prepare_season_plans_v119(
        launch_payload,
        opponent_tyre_strategy_provider=opponent_tyre_strategy_provider,
    )
    if len(plans) != 18 or tuple(plan.gp for plan in plans) != OFFICIAL_GPS:
        raise ValueError("V297 requires the validated official 18-GP V119 season")

    published = publish_rain_enabled_season_v296(
        plans,
        target,
        rain_intensity_by_gp=rain_intensity_by_gp,
        rain_override=rain_override,
        plan_adjuster=plan_adjuster,
        launch_metadata={
            "version": VERSION,
            "season_preparation": "V119",
            "weather_input_preparation": "V293/V292",
            "race_weather_physics": "V295/V294/V40",
            "dashboard_contract": "V104",
            "between_round_plan_adjuster": plan_adjuster is not None,
        },
    )
    dashboard = dict(published.dashboard)
    return {
        "status": "completed",
        "simulation_started": True,
        "completed_grands_prix": published.season.completed_grands_prix,
        "driver_count": len(published.season.championship.drivers),
        "grand_prix_order": list(published.season.grand_prix_order),
        "dashboard": dashboard,
        "dashboard_path": str(published.dashboard_path),
        "opponent_ai": preparation["opponent_ai"],
        "tyre_strategy": preparation["tyre_strategy"],
        "fuel_calculated_driver_count": preparation["fuel_calculated_driver_count"],
        "fuel_rule": preparation["fuel_rule"],
        "temperature_preparation": temperature_preparation,
        "weather_integration": dashboard["weather_integration"],
        "message": "The 18 V119-prepared Grand Prix have been simulated with procedural rain and published.",
    }


__all__ = ["VERSION", "launch_rain_enabled_season_v297"]
