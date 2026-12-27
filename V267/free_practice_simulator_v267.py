"""V267 — 60-minute free-practice simulation on the pinned V40/V41 physics.

The player and AI choose private fuel/orientation/programme inputs. Tyres and
best-lap results form the public classification. No wet-tyre physics is claimed.
"""
from __future__ import annotations

import hashlib
import json
import math
import random
from pathlib import Path
from typing import Any, Mapping

from f1_driver_ai_v51 import RaceSituationV51, decide_driver_action_v51
from f1_engine_reliability_v41 import (
    EngineLapConditions, EngineState, EngineWearConfig, weighted_engine_health,
)
from f1_integrated_physics_v41 import simulate_integrated_lap
from f1_race_physics_v40 import (
    ENGINE_MODES, LapConditions, PhysicsConfig, TyreState, Weather,
)
from V114.f1_new_game_setup_v114 import OFFICIAL_GPS, OFFICIAL_TEAMS
from V116.f1_simplified_engine_inputs_v116 import (
    build_simplified_circuit_profile_v116, load_driver_profiles_v116,
)
from V132.f1_detailed_portion_chrono_v132 import calculate_team_car_chrono_v132
from V236.free_practice_planner_v236 import PROGRAMS
from V237.setup_penalty_engine_v237 import PARAMETER_ORDER
from V244.setup_optima_snapshot_adapter_v244 import (
    calculate_setup_penalty_v244, load_seed_snapshots_v244,
    validate_engine_calibration_v244,
)
from V254.ai_free_practice_agent_v254 import build_opponent_practice_plan_v254
from V266.free_practice_session_v266 import (
    FUEL_PERCENTAGES, TECHNICAL_PROGRAMS, build_public_practice_classification_v266,
)
from V285.session_sector_timing_v285 import calculate_three_sector_times_v285

VERSION = "V267"
SEASON = 2027
SESSION_DURATION_MINUTES = 60
SESSION_DURATION_SECONDS = SESSION_DURATION_MINUTES * 60
STANDARD_RACE_DISTANCE_KM = 305.0
FUEL_MARGIN_LAPS = 2
SLICK_COMPOUNDS = {"soft": "Soft", "medium": "Medium", "hard": "Hard"}
DRIVING_TO_TYRE_MODE = {
    "ATTACK": "Attack", "PRESERVE": "Preservation",
    "DEFEND": "Normal", "NORMAL": "Normal",
}


class FreePracticeSimulationError(ValueError):
    """Raised when the requested session cannot be simulated without assumptions."""


def _seed(*parts: Any) -> int:
    raw = "|".join(str(part) for part in parts).encode("utf-8")
    return int.from_bytes(hashlib.sha256(raw).digest()[:8], "big")


def _validate_setup(value: Any, label: str) -> dict[str, int]:
    if not isinstance(value, Mapping) or set(value) != set(PARAMETER_ORDER):
        raise FreePracticeSimulationError(
            f"{label} must contain exactly the eight official setup parameters"
        )
    result: dict[str, int] = {}
    for key in PARAMETER_ORDER:
        item = value[key]
        if isinstance(item, bool) or not isinstance(item, int) or not 0 <= item <= 100:
            raise FreePracticeSimulationError(f"{label}.{key} must be an integer from 0 to 100")
        result[key] = item
    return result


def _validate_choice(choice: Any) -> dict[str, Any]:
    if not isinstance(choice, Mapping):
        raise FreePracticeSimulationError("A free-practice session choice is required")
    session = choice.get("session")
    orientation = choice.get("programme")
    technical = choice.get("technical_program")
    fuel = choice.get("fuel_percent")
    tyre = choice.get("tyre_compound")
    if type(session) is not int or session not in (1, 2, 3):
        raise FreePracticeSimulationError("Session must be 1, 2 or 3")
    if orientation not in ("race", "qualifying"):
        raise FreePracticeSimulationError("Orientation must be race or qualifying")
    if technical not in TECHNICAL_PROGRAMS or technical not in PROGRAMS:
        raise FreePracticeSimulationError("Unknown technical practice programme")
    if type(fuel) is not int or fuel not in FUEL_PERCENTAGES:
        raise FreePracticeSimulationError("Fuel must be 10, 25, 50 or 100 percent")
    if tyre not in SLICK_COMPOUNDS:
        raise FreePracticeSimulationError(
            "V40/V41 practice physics currently supports Soft, Medium and Hard only; "
            "intermediate and wet tyres remain blocked until their physical model is integrated"
        )
    return {
        "session": session, "programme": orientation,
        "technical_program": technical, "fuel_percent": fuel,
        "tyre_compound": tyre,
    }


def _load_engine_calibration(root: Path) -> tuple[dict[str, Any], list[dict[str, Any]]]:
    snapshots = load_seed_snapshots_v244(root)
    path = root / "V251" / "engine_session_targets_2027.json"
    try:
        payload = json.loads(path.read_text(encoding="utf-8"))
        if payload.get("version") != "V251_ENGINE_SESSION_CALIBRATION" or payload.get("season") != SEASON:
            raise ValueError("Unexpected V251 calibration envelope")
        records = validate_engine_calibration_v244(payload.get("records", []), season=SEASON)
    except (OSError, UnicodeDecodeError, json.JSONDecodeError, TypeError, ValueError) as error:
        raise FreePracticeSimulationError("Approved V251 setup calibration is unavailable or invalid") from error
    return snapshots, records


def _opponent_private_choice_v267(gp: str, driver: str, session: int, seed: int,
                                  ai_driver: Mapping[str, Any]) -> dict[str, Any]:
    rng = random.Random(_seed(VERSION, gp, driver, session, seed))
    ai_session = ai_driver["sessions"][session - 1]
    return {
        "programme": rng.choice(("race", "qualifying")),
        "technical_program": ai_session["program"],
        "fuel_percent": rng.choice(FUEL_PERCENTAGES),
        "tyre_compound": rng.choice(tuple(SLICK_COMPOUNDS)),
    }


def _fuel_load_kg_v267(fuel_percent: int, fuel_reference_kg: float) -> float:
    if type(fuel_percent) is not int or fuel_percent not in FUEL_PERCENTAGES:
        raise FreePracticeSimulationError("Fuel must be 10, 25, 50 or 100 percent")
    if not math.isfinite(fuel_reference_kg) or fuel_reference_kg <= 0:
        raise FreePracticeSimulationError("Fuel reference load must be positive and finite")
    return fuel_reference_kg * fuel_percent / 100.0


def _simulate_driver_v267(
    profile: Any,
    *,
    base_lap_time_s: float,
    setup: Mapping[str, int],
    choice: Mapping[str, Any],
    gp: str,
    circuit: Any,
    weather: Any,
    physics_config: Any,
    engine_config: Any,
    snapshots: Mapping[str, Any],
    engine_calibration: list[dict[str, Any]],
    fuel_reference_kg: float,
    max_laps: int,
) -> dict[str, Any]:
    session_target = "RACE" if choice["programme"] == "race" else "QUALIFYING"
    setup_result = calculate_setup_penalty_v244(
        setup, snapshots, engine_calibration, gp=gp, season=SEASON,
        weather="DRY", session=session_target,
    )
    setup_penalty = float(setup_result["total_penalty_seconds_per_lap"])
    fuel_kg = _fuel_load_kg_v267(choice["fuel_percent"], fuel_reference_kg)
    expected_burn = (
        physics_config.fuel_burn_kg_per_km * circuit.lap_distance_km
        * circuit.engine_load_index * ENGINE_MODES["Normal"] * weather.wind_factor
    )
    if not math.isfinite(expected_burn) or expected_burn <= 0:
        raise FreePracticeSimulationError("V40 returned an invalid fuel consumption rate")

    tyre = TyreState(SLICK_COMPOUNDS[choice["tyre_compound"]])
    engine = EngineState()
    elapsed_s = 0.0
    best_lap_s: float | None = None
    last_lap_s: float | None = None
    best_compound = tyre.compound
    best_sector_timing: dict[str, Any] | None = None
    completed_laps = 0
    for lap in range(1, max_laps + 1):
        if elapsed_s >= SESSION_DURATION_SECONDS or fuel_kg + 1e-9 < expected_burn:
            break
        rubber = max(0.0, min(100.0, 100.0 * (1.0 - tyre.wear)))
        temperature = tyre.temperature_c
        if temperature is None:
            temperature = (weather.track_temp_c if weather.track_temp_c is not None
                           else circuit.reference_track_temp_c) + 5.0
        compound_config = physics_config.compounds[tyre.compound]
        situation = RaceSituationV51(
            lap=lap, race_laps=max_laps, position=1,
            gap_ahead_s=None, gap_behind_s=None,
            rubber_remaining_percent=rubber,
            tyre_temperature_c=temperature,
            tyre_cliff_active=tyre.wear >= compound_config.cliff_start_wear,
            engineer_window_remaining_percent=35.0,
            rain_intensity=0.0, recommended_compound=tyre.compound,
            current_compound=tyre.compound,
            fuel_margin_laps=fuel_kg / expected_burn,
            safety_car=False,
        )
        decision = decide_driver_action_v51(profile, situation)
        tire_conditions = LapConditions(
            engine_mode="Normal",
            tyre_mode=DRIVING_TO_TYRE_MODE[decision.driving_mode],
            safety_car=False, traffic_intensity=0.0, rain_intensity=0.0,
        )
        engine_conditions = EngineLapConditions(
            mode="Normal", engine_load_index=circuit.engine_load_index,
        )
        integrated = simulate_integrated_lap(
            lap=lap, circuit=circuit, weather=weather,
            compound=tyre.compound, tyre_state=tyre, engine_state=engine,
            fuel_before_kg=fuel_kg,
            driver_tire_score=profile.tyre_management,
            tire_conditions=tire_conditions, engine_conditions=engine_conditions,
            race_config=physics_config, engine_config=engine_config,
        )
        physics = integrated.race_physics
        fuel_after = float(physics.fuel_after_kg)
        if not math.isfinite(fuel_after):
            raise FreePracticeSimulationError("V40 returned non-finite fuel after a practice lap")
        lap_time = float(base_lap_time_s) + float(physics.total_physics_delta_s) + setup_penalty
        if not math.isfinite(lap_time) or lap_time <= 0:
            raise FreePracticeSimulationError("V40 returned an invalid practice lap time")
        elapsed_s += lap_time
        last_lap_s = round(lap_time, 3)
        if best_lap_s is None or lap_time < best_lap_s:
            best_lap_s = lap_time
            best_compound = tyre.compound
            best_sector_timing = calculate_three_sector_times_v285(gp, lap_time)
        completed_laps += 1
        fuel_kg = max(0.0, fuel_after)
        if fuel_kg <= 1e-9:
            break

    return {
        "best_lap_s": None if best_lap_s is None else round(best_lap_s, 3),
        "last_lap_s": last_lap_s,
        "best_sector_times_s": None if best_sector_timing is None else best_sector_timing["sector_times_s"],
        "best_sector_cumulative_times_s": None if best_sector_timing is None else best_sector_timing["cumulative_times_s"],
        "tyre_compound": best_compound.lower(),
        "completed_laps": completed_laps,
        "fuel_remaining_kg_internal": round(fuel_kg, 4),
        "setup_penalty_s_per_lap_internal": round(setup_penalty, 6),
        "engine_health_internal": round(weighted_engine_health(engine), 4),
    }


def simulate_free_practice_session_v267(
    gp: str,
    player_team: str,
    choice: Any,
    player_setup: Any,
    *,
    seed: int = 20261227,
    root: str | Path | None = None,
) -> dict[str, Any]:
    """Run one complete 60-minute dry practice session for all 18 drivers.

    The player's eight selected setup values are shared by the three cars of
    their team for this session. Rivals use V254 imperfect AI setup estimates.
    The public response contains best laps and visible tyres only.
    """
    if gp not in OFFICIAL_GPS:
        raise FreePracticeSimulationError("Unknown official Grand Prix")
    if player_team not in OFFICIAL_TEAMS:
        raise FreePracticeSimulationError("Player team must be one of the six official teams")
    if type(seed) is not int or seed < 0:
        raise FreePracticeSimulationError("Seed must be a non-negative integer")
    session_choice = _validate_choice(choice)
    selected_setup = _validate_setup(player_setup, "player_setup")

    repository_root = Path(root) if root is not None else Path(__file__).resolve().parents[1]
    snapshots, calibration = _load_engine_calibration(repository_root)
    try:
        car_chronos = {
            team: calculate_team_car_chrono_v132(team, gp)["chrono_after_car_s"]
            for team in OFFICIAL_TEAMS
        }
    except (OSError, ValueError, KeyError, TypeError) as error:
        raise FreePracticeSimulationError(
            f"No approved base lap-time anchor is available for {gp}; "
            "the 18-GP calendar is preserved, but this circuit cannot yet be simulated"
        ) from error

    circuit = build_simplified_circuit_profile_v116(gp)
    weather = Weather(air_temp_c=22.0, track_temp_c=30.0)
    physics_config = PhysicsConfig()
    engine_config = EngineWearConfig()
    # The 100% reference is the V40 fuel required for a 305 km race plus the
    # already-approved two-lap margin; 10/25/50% are fractions of this load.
    fuel_reference_distance_km = STANDARD_RACE_DISTANCE_KM + FUEL_MARGIN_LAPS * circuit.lap_distance_km
    fuel_reference_kg = (
        physics_config.fuel_burn_kg_per_km * fuel_reference_distance_km
        * circuit.engine_load_index * ENGINE_MODES["Normal"] * weather.wind_factor
    )
    if not math.isfinite(fuel_reference_kg) or fuel_reference_kg <= 0:
        raise FreePracticeSimulationError("V40 fuel reference calculation is invalid")

    profiles = load_driver_profiles_v116()
    if len(profiles) != 18:
        raise FreePracticeSimulationError("The official 18-driver roster is unavailable")
    ai_plan = build_opponent_practice_plan_v254(
        gp, player_team, season=SEASON, seed=seed,
    )
    ai_by_driver = {
        driver["driver"]: driver
        for team in ai_plan["teams"] for driver in team["drivers"]
    }
    if len(ai_by_driver) != 15:
        raise FreePracticeSimulationError("V254 did not return the exact 15 rival drivers")
    max_laps = min(100, max(2, math.ceil(SESSION_DURATION_SECONDS / min(car_chronos.values())) + 2))

    raw_rows = []
    for index, profile in enumerate(profiles, start=1):
        if profile.team == player_team:
            driver_choice = session_choice
            driver_setup = selected_setup
        else:
            ai_driver = ai_by_driver.get(profile.driver)
            if ai_driver is None:
                raise FreePracticeSimulationError(f"V254 missing rival driver {profile.driver}")
            driver_choice = _opponent_private_choice_v267(
                gp, profile.driver, session_choice["session"], seed, ai_driver,
            )
            driver_setup = _validate_setup(ai_driver["selected_setup"], f"AI setup {profile.driver}")
        result = _simulate_driver_v267(
            profile, base_lap_time_s=car_chronos[profile.team],
            setup=driver_setup, choice=driver_choice, gp=gp, circuit=circuit,
            weather=weather, physics_config=physics_config, engine_config=engine_config,
            snapshots=snapshots, engine_calibration=calibration,
            fuel_reference_kg=fuel_reference_kg, max_laps=max_laps,
        )
        raw_rows.append({
            "driver_id": f"CAR-{index:02d}",
            "driver": profile.driver,
            "team": profile.team,
            "tyre_compound": result["tyre_compound"],
            "elapsed_s": result["best_lap_s"],
            "last_lap_s": result["last_lap_s"],
            "sector_times_s": result["best_sector_times_s"],
            "sector_cumulative_times_s": result["best_sector_cumulative_times_s"],
        })

    public = build_public_practice_classification_v266(raw_rows, session_choice["session"])
    if public["driver_count"] != 18 or len(public["classification"]) != 18:
        raise FreePracticeSimulationError("The practice session did not classify all 18 drivers")
    return {
        "version": VERSION,
        "gp": gp,
        "session": session_choice["session"],
        "session_duration_minutes": SESSION_DURATION_MINUTES,
        "classification_basis": "best_valid_lap_within_the_60_minute_session",
        "sector_timing_method": "V285 modelled three-sector split; equal-distance boundaries and provisional V132 category speeds; not official FIA timing-loop coordinates",
        "classification": public["classification"],
        "driver_count": 18,
        "tyres_visible": True,
        "fuel_orientation_and_technical_programme_hidden": True,
        "hidden_optima_exposed": False,
        "physics_source": "V40_V41_integrated_lap_physics",
        "setup_penalty_source": "V244_V251_approved_targets_and_V237_linear_penalty",
        "fuel_load_basis": "V40 fuel burn over 305 km plus two-lap margin; selected percentage applied privately",
        "wet_physics_status": "not_integrated",
        "calendar_scope": "18 official circuits retained; Hockenheim and Nürburgring blocked pending approved base chrono anchors",
    }


__all__ = [
    "VERSION", "SESSION_DURATION_MINUTES", "STANDARD_RACE_DISTANCE_KM",
    "FUEL_MARGIN_LAPS", "FreePracticeSimulationError", "_fuel_load_kg_v267",
    "simulate_free_practice_session_v267",
]
