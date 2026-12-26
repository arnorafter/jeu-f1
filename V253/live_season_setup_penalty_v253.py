"""V253 — bind approved setup penalties to the active V91/V103 season path.

V119 builds V103 plans from explicit race inputs. This adapter adds the
approved RACE setup penalty to those actual V91 cars/configs before V103 runs.
The caller supplies each driver's eight selected controls for every GP.
"""
from __future__ import annotations

import json
from dataclasses import replace
from pathlib import Path
from typing import Any, Mapping, Sequence

from V103.f1_safety_car_season_v103 import GrandPrixPlanV103
from V114.f1_new_game_setup_v114 import OFFICIAL_GPS
from V244.setup_optima_snapshot_adapter_v244 import (
    calculate_setup_penalty_v244,
    load_seed_snapshots_v244,
    validate_engine_calibration_v244,
)

VERSION = "V253"
SEASON = 2027
ENGINE_CALIBRATION_PATH = Path("V251") / "engine_session_targets_2027.json"


class LiveSeasonSetupError(ValueError):
    """Raised when an active V103 season cannot safely receive setup penalties."""


def _load_approved_sources(root: Path):
    snapshots = load_seed_snapshots_v244(root)
    calibration_path = root / ENGINE_CALIBRATION_PATH
    if not calibration_path.is_file():
        raise LiveSeasonSetupError("Approved engine session calibration is missing")
    try:
        payload = json.loads(calibration_path.read_text(encoding="utf-8"))
        if not isinstance(payload, dict) or payload.get("version") != "V251_ENGINE_SESSION_CALIBRATION":
            raise ValueError("Invalid calibration envelope")
        if payload.get("season") != SEASON:
            raise ValueError("Calibration season mismatch")
        calibration = validate_engine_calibration_v244(payload.get("records", []), season=SEASON)
    except (OSError, UnicodeDecodeError, json.JSONDecodeError, TypeError, ValueError) as error:
        raise LiveSeasonSetupError("Approved engine session calibration is invalid") from error
    return snapshots, calibration


def prepare_grand_prix_plan_v253(
    plan: GrandPrixPlanV103,
    selected_setups_by_driver: Mapping[str, Mapping[str, Any]],
    *,
    season: int = SEASON,
    weather: str = "DRY",
    root: str | Path | None = None,
) -> GrandPrixPlanV103:
    """Return a V103 plan with approved per-driver RACE penalties bound to V91."""
    if plan.gp not in OFFICIAL_GPS:
        raise LiveSeasonSetupError("Unknown Grand Prix")
    if season != SEASON:
        raise LiveSeasonSetupError("No approved setup calibration exists for this season")
    if weather != "DRY" or plan.config.weather.rain_intensity > 0 or any(
        rain > 0 for rain in plan.config.rain_by_lap.values()
    ):
        raise LiveSeasonSetupError(
            "The active V91 season engine is currently dry-only; wet-tyre physics is not integrated"
        )
    if len(plan.cars) != 18 or len({car.car_id for car in plan.cars}) != 18:
        raise LiveSeasonSetupError("Exactly 18 uniquely identified cars are required")
    drivers = {car.profile.driver for car in plan.cars}
    if not isinstance(selected_setups_by_driver, Mapping) or set(selected_setups_by_driver) != drivers:
        raise LiveSeasonSetupError("A selected eight-parameter setup is required for every driver")

    repository_root = Path(root) if root is not None else Path(__file__).resolve().parents[1]
    snapshots, calibration = _load_approved_sources(repository_root)
    prepared_cars = []
    for car in plan.cars:
        try:
            result = calculate_setup_penalty_v244(
                selected_setups_by_driver[car.profile.driver], snapshots, calibration,
                gp=plan.gp, season=season, weather=weather, session="RACE",
            )
            penalty = result["total_penalty_seconds_per_lap"]
            if isinstance(penalty, bool) or not isinstance(penalty, (int, float)) or penalty < 0:
                raise ValueError("Invalid resolved penalty")
        except (KeyError, TypeError, ValueError) as error:
            raise LiveSeasonSetupError(
                f"Invalid or incomplete setup for driver {car.profile.driver}"
            ) from error
        prepared_cars.append(replace(car, setup_penalty_seconds_per_lap=float(penalty)))

    prepared_config = replace(plan.config, require_setup_penalty=True)
    prepared_config.validate(tuple(prepared_cars))
    return replace(plan, cars=tuple(prepared_cars), config=prepared_config)


def prepare_season_plans_v253(
    plans: Sequence[GrandPrixPlanV103],
    selected_setups_by_gp: Mapping[str, Mapping[str, Mapping[str, Any]]],
    *,
    season: int = SEASON,
    weather_by_gp: Mapping[str, str] | None = None,
    root: str | Path | None = None,
) -> tuple[GrandPrixPlanV103, ...]:
    """Prepare every supplied round; require one explicit setup per driver/GP."""
    ordered = tuple(plans)
    if tuple(plan.gp for plan in ordered) != OFFICIAL_GPS:
        raise LiveSeasonSetupError("The complete official 18-GP order is required")
    if not isinstance(selected_setups_by_gp, Mapping) or set(selected_setups_by_gp) != set(OFFICIAL_GPS):
        raise LiveSeasonSetupError("Selected setups must cover all 18 Grand Prix")
    weather_map = weather_by_gp or {gp: "DRY" for gp in OFFICIAL_GPS}
    if set(weather_map) != set(OFFICIAL_GPS):
        raise LiveSeasonSetupError("Weather selections must cover all 18 Grand Prix")
    return tuple(
        prepare_grand_prix_plan_v253(
            plan, selected_setups_by_gp[plan.gp], season=season,
            weather=weather_map[plan.gp], root=root,
        )
        for plan in ordered
    )


__all__ = [
    "VERSION", "LiveSeasonSetupError", "prepare_grand_prix_plan_v253",
    "prepare_season_plans_v253",
]
