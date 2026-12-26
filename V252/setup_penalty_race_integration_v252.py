"""V252 — resolve approved setup targets and bind per-lap penalties to V86.

The player supplies only their eight selected controls. Hidden targets are loaded
from the immutable approved snapshots, resolved internally, and reduced to one
per-car penalty value. No target or parameter-level deviation is returned.
V86 remains dry-only until its wet-tyre physics is implemented.
"""
from __future__ import annotations

import json
from dataclasses import dataclass, replace
from pathlib import Path
from typing import Any, Mapping, Sequence

from V114.f1_new_game_setup_v114 import OFFICIAL_GPS
from V244.setup_optima_snapshot_adapter_v244 import (
    calculate_setup_penalty_v244,
    load_seed_snapshots_v244,
    validate_engine_calibration_v244,
)
from V86.f1_integrated_race_engine_v86 import RaceCarV86, RaceConfigV86

VERSION = "V252"
SEASON = 2027
ENGINE_CALIBRATION_PATH = Path("V251") / "engine_session_targets_2027.json"


class SetupRaceIntegrationError(ValueError):
    """Raised when approved setup data cannot safely be applied to a race."""


@dataclass(frozen=True)
class PreparedRaceInputsV252:
    cars: tuple[RaceCarV86, ...]
    config: RaceConfigV86
    status: Mapping[str, Any]


def prepare_race_inputs_v252(
    cars: Sequence[RaceCarV86],
    config: RaceConfigV86,
    selected_setups: Mapping[str, Mapping[str, Any]],
    *,
    gp: str,
    season: int,
    weather: str,
    root: str | Path | None = None,
) -> PreparedRaceInputsV252:
    """Return V86 cars/config with approved RACE penalties bound per car.

    This integration intentionally accepts DRY only because V86 rejects wet
    tyre physics. Wet and soaked setup targets remain available to the wider
    setup pipeline but are not falsely presented as race-simulatable here.
    """
    if gp not in OFFICIAL_GPS:
        raise SetupRaceIntegrationError("Unknown Grand Prix")
    if season != SEASON:
        raise SetupRaceIntegrationError("No approved setup calibration exists for this season")
    if weather != "DRY" or config.weather.rain_intensity > 0 or any(
        rain > 0 for rain in config.rain_by_lap.values()
    ):
        raise SetupRaceIntegrationError(
            "V86 setup integration is currently dry-only; wet-tyre physics is not integrated"
        )
    if len(cars) != 18 or len({car.car_id for car in cars}) != 18:
        raise SetupRaceIntegrationError("Exactly 18 uniquely identified cars are required")
    car_ids = {car.car_id for car in cars}
    if not isinstance(selected_setups, Mapping) or set(selected_setups) != car_ids:
        raise SetupRaceIntegrationError("A selected eight-parameter setup is required for every car")

    repository_root = Path(root) if root is not None else Path(__file__).resolve().parents[1]
    snapshots = load_seed_snapshots_v244(repository_root)
    calibration_path = repository_root / ENGINE_CALIBRATION_PATH
    if not calibration_path.is_file():
        raise SetupRaceIntegrationError("Approved engine session calibration is missing")
    try:
        payload = json.loads(calibration_path.read_text(encoding="utf-8"))
        if not isinstance(payload, dict) or payload.get("version") != "V251_ENGINE_SESSION_CALIBRATION":
            raise ValueError("Invalid calibration envelope")
        if payload.get("season") != season:
            raise ValueError("Calibration season mismatch")
        calibration = validate_engine_calibration_v244(payload.get("records", []), season=season)
    except (OSError, UnicodeDecodeError, json.JSONDecodeError, TypeError, ValueError) as error:
        raise SetupRaceIntegrationError("Approved engine session calibration is invalid") from error

    prepared = []
    penalties: dict[str, float] = {}
    for car in cars:
        try:
            result = calculate_setup_penalty_v244(
                selected_setups[car.car_id], snapshots, calibration,
                gp=gp, season=season, weather=weather, session="RACE",
            )
            penalty = result["total_penalty_seconds_per_lap"]
            if isinstance(penalty, bool) or not isinstance(penalty, (int, float)) or penalty < 0:
                raise ValueError("Invalid resolved penalty")
        except (KeyError, TypeError, ValueError) as error:
            raise SetupRaceIntegrationError(
                f"Invalid or incomplete setup for car {car.car_id}"
            ) from error
        penalties[car.car_id] = float(penalty)
        prepared.append(replace(car, setup_penalty_seconds_per_lap=float(penalty)))

    prepared_config = replace(config, require_setup_penalty=True)
    prepared_config.validate(tuple(prepared))
    return PreparedRaceInputsV252(
        cars=tuple(prepared),
        config=prepared_config,
        status={
            "version": VERSION,
            "gp": gp,
            "season": season,
            "weather": weather,
            "session": "RACE",
            "cars_with_approved_penalty": len(penalties),
            "setup_penalty_applied_per_lap": True,
            "hidden_optima_exposed": False,
            "parameter_breakdown_exposed": False,
        },
    )


__all__ = [
    "VERSION", "SetupRaceIntegrationError", "PreparedRaceInputsV252",
    "prepare_race_inputs_v252",
]
