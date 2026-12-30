"""V117 — strict builder from explicit new-game inputs to V103 season plans."""
from __future__ import annotations

import math
from dataclasses import replace
from typing import Any

from f1_integrated_race_engine_v91 import PitPlanV91, RaceCarV91, RaceConfigV91
from f1_race_physics_v40 import Weather
from f1_safety_car_orchestration_v98 import SafetyCarPlanV98
from f1_safety_car_season_v103 import GrandPrixPlanV103
from f1_tyre_strategy_v94 import validate_dry_strategy_v94
from V114.f1_new_game_setup_v114 import OFFICIAL_GPS
from V187.f1_starting_grid_v187 import build_starting_grid_v187
from V123.f1_historical_race_reference_v123 import get_gp_reference_v123
from V275.circuit_base_chrono_binding_v275 import bind_circuit_base_chrono_to_cars_v275, build_circuit_base_chrono_by_gp_v275
from V116.f1_simplified_engine_inputs_v116 import (
    build_simplified_circuit_profile_v116, load_driver_profiles_v116,
)
from V273.f1_season_seed_generator_v273 import generate_season_seeds_v273
from V272.official_race_distance_reference_v272 import get_official_race_distance_v272


def _finite_number(value: Any, label: str, minimum: float = 0.0) -> float:
    if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value):
        raise ValueError(f"{label} must be a finite number")
    if value < minimum:
        raise ValueError(f"{label} must be at least {minimum}")
    return float(value)


def _build_cars(payload: Any, initial_base_lap_time_s: float) -> tuple[RaceCarV91, ...]:
    if not isinstance(payload, list) or len(payload) != 18:
        raise ValueError("V117 requires 18 explicit driver race inputs")
    profiles = load_driver_profiles_v116()
    by_name = {profile.driver: profile for profile in profiles}
    inputs = {}
    for item in payload:
        if not isinstance(item, dict):
            raise ValueError("V117 driver race input must be an object")
        name = item.get("driver")
        if not isinstance(name, str) or name not in by_name or name in inputs:
            raise ValueError(f"V117 unknown or duplicate driver: {name!r}")
        inputs[name] = item
    if set(inputs) != set(by_name):
        raise ValueError("V117 driver race inputs must cover the official 18-driver roster")

    cars = []
    for index, profile in enumerate(profiles, 1):
        item = inputs[profile.driver]
        fuel = _finite_number(item.get("initial_fuel_kg"), f"{profile.driver} initial_fuel_kg", 0.1)
        compound = item.get("starting_compound")
        if compound not in ("Soft", "Medium", "Hard"):
            raise ValueError(f"V117 {profile.driver} starting_compound must be Soft, Medium or Hard")
        crew_default = RaceCarV91.__dataclass_fields__["crew_skill"].default
        crew = item.get("crew_skill", crew_default)
        if type(crew) is not int or not 0 <= crew <= 100:
            raise ValueError(f"V117 {profile.driver} crew_skill must be an integer in 0..100")
        variation_default = RaceCarV91.__dataclass_fields__["pace_variation_s"].default
        variation = _finite_number(
            item.get("pace_variation_s", variation_default),
            f"{profile.driver} pace_variation_s",
        )
        cars.append(RaceCarV91(
            f"CAR-{index:02d}", profile, initial_base_lap_time_s, fuel, compound,
            crew_skill=crew, pace_variation_s=variation,
        ))
    return tuple(cars)


def _rounds_with_v273_seeds(payload: dict[str, Any], rounds: list[Any]) -> list[dict[str, Any]]:
    """Fill only absent technical seeds; preserve every explicitly supplied seed."""
    normalized: list[dict[str, Any]] = []
    explicit_seeds: dict[str, int] = {}
    for expected_gp, item in zip(OFFICIAL_GPS, rounds):
        if not isinstance(item, dict) or item.get("gp") != expected_gp:
            raise ValueError(f"V117 round order mismatch; expected {expected_gp!r}")
        row = dict(item)
        if "seed" in row:
            explicit_seeds[expected_gp] = row["seed"]
        normalized.append(row)

    missing = [row["gp"] for row in normalized if "seed" not in row]
    if not missing:
        return normalized
    season_name = payload.get("season_name")
    if not isinstance(season_name, str) or not season_name.strip():
        raise ValueError(
            "V117 missing race seeds: provide season_name to generate them with V273 "
            "or supply an explicit integer seed for every Grand Prix"
        )
    generated = generate_season_seeds_v273({
        "schema_version": 1,
        "season_name": season_name,
        "seeds": explicit_seeds,
    })
    by_gp = {row["gp"]: row["seed"] for row in generated["seeds"]}
    for row in normalized:
        row["seed"] = by_gp[row["gp"]]
    return normalized


def _build_round(gp: str, cars: tuple[RaceCarV91, ...], item: Any, base_chrono_s: float) -> GrandPrixPlanV103:
    if not isinstance(item, dict) or item.get("gp") != gp:
        raise ValueError(f"V117 round order mismatch; expected {gp!r}")
    laps = item["race_laps"] if "race_laps" in item else get_official_race_distance_v272(gp)["race_laps"]
    if type(laps) is not int or laps < 3 or laps > 200:
        raise ValueError(f"V117 {gp} race_laps must be an integer from 3 to 200")
    air = _finite_number(item.get("air_temp_c"), f"{gp} air_temp_c", -20.0)
    track = _finite_number(item.get("track_temp_c"), f"{gp} track_temp_c", -20.0)
    pit_loss = _finite_number(item.get("pit_lane_loss_s"), f"{gp} pit_lane_loss_s", 0.1)
    seed = item.get("seed")
    if type(seed) is not int:
        raise ValueError(f"V117 {gp} seed must be an integer")

    raw_pits = item.get("pit_plans")
    if not isinstance(raw_pits, list):
        raise ValueError(f"V117 {gp} pit_plans must be an explicit list")
    driver_to_car = {car.profile.driver: car.car_id for car in cars}
    pit_plans = []
    for pit in raw_pits:
        if not isinstance(pit, dict) or pit.get("driver") not in driver_to_car:
            raise ValueError(f"V117 {gp} pit plan references an unknown driver")
        lap = pit.get("lap")
        if type(lap) is not int:
            raise ValueError(f"V117 {gp} pit lap must be an integer")
        pit_plans.append(PitPlanV91(lap, driver_to_car[pit["driver"]], pit.get("compound")))

    raw_sc = item.get("safety_car")
    sc_plan = None
    sc_laps = ()
    if raw_sc is not None:
        if not isinstance(raw_sc, dict):
            raise ValueError(f"V117 {gp} safety_car must be an object or null")
        sc_plan = SafetyCarPlanV98(
            raw_sc.get("deploy_lap"), raw_sc.get("queue_lap"),
            raw_sc.get("release_lapped_cars"), raw_sc.get("call_in_lap"),
            raw_sc.get("restart_lap"),
        )
        sc_plan.validate(laps, tuple(range(sc_plan.deploy_lap, sc_plan.restart_lap)))
        sc_laps = tuple(range(sc_plan.deploy_lap, sc_plan.restart_lap))

    config = RaceConfigV91(
        race_laps=laps,
        circuit=build_simplified_circuit_profile_v116(gp),
        weather=Weather(air_temp_c=air, track_temp_c=track),
        pit_lane_loss_s=pit_loss,
        safety_car_laps=sc_laps,
        pit_plans=tuple(pit_plans),
        seed=seed,
    )
    round_cars = bind_circuit_base_chrono_to_cars_v275(cars, gp, base_chrono_s)
    # V284: starting compounds may vary by Grand Prix. Legacy payloads without
    # this map retain the original car-level starting_compound unchanged.
    round_compounds = item.get("starting_compounds")
    if round_compounds is not None:
        if not isinstance(round_compounds, dict):
            raise ValueError(f"V117 {gp} starting_compounds must be an object")
        expected_drivers = {car.profile.driver for car in round_cars}
        if set(round_compounds) != expected_drivers:
            raise ValueError(f"V117 {gp} starting_compounds must cover exactly the 18 official drivers")
        invalid = {
            driver: compound for driver, compound in round_compounds.items()
            if compound not in ("Soft", "Medium", "Hard")
        }
        if invalid:
            raise ValueError(f"V117 {gp} starting_compounds contains an unsupported slick compound")
        round_cars = tuple(
            replace(car, starting_compound=round_compounds[car.profile.driver])
            for car in round_cars
        )
    validate_dry_strategy_v94(round_cars, config)
    qualifying_order = item.get("qualifying_order")
    starting_grid_order = None
    if qualifying_order is not None:
        if not isinstance(qualifying_order, list) or any(
            not isinstance(driver, str) or not driver.strip() for driver in qualifying_order
        ):
            raise ValueError(f"V117 {gp} qualifying_order must be a list of driver names")
        driver_to_car = {car.profile.driver: car.car_id for car in round_cars}
        unknown = set(qualifying_order) - set(driver_to_car)
        if unknown:
            raise ValueError(f"V117 {gp} qualifying_order contains unknown drivers")
        if len(qualifying_order) != 18 or len(set(qualifying_order)) != 18:
            raise ValueError(f"V117 {gp} qualifying_order must contain all 18 drivers exactly once")
        qualifying_car_order = tuple(driver_to_car[driver] for driver in qualifying_order)
        grid = build_starting_grid_v187(
            qualifying_car_order, tuple(car.car_id for car in round_cars)
        )
        starting_grid_order = tuple(slot.car_id for slot in grid.slots)
    return GrandPrixPlanV103(
        gp, round_cars, config, sc_plan, get_gp_reference_v123(gp),
        starting_grid_order,
    )


def build_season_plans_v117(payload: Any) -> tuple[GrandPrixPlanV103, ...]:
    """Build all 18 V103 plans from explicit race inputs and V273 technical seeds."""
    if not isinstance(payload, dict) or payload.get("schema_version") != 1:
        raise ValueError("V117 unsupported season input schema")
    base_chronos = build_circuit_base_chrono_by_gp_v275()
    cars = _build_cars(payload.get("drivers"), base_chronos[OFFICIAL_GPS[0]])
    rounds = payload.get("rounds")
    if not isinstance(rounds, list) or len(rounds) != 18:
        raise ValueError("V117 requires 18 explicit Grand Prix configurations")
    rounds = _rounds_with_v273_seeds(payload, rounds)
    plans = tuple(_build_round(gp, cars, item, base_chronos[gp]) for gp, item in zip(OFFICIAL_GPS, rounds))
    if tuple(plan.gp for plan in plans) != OFFICIAL_GPS:
        raise ValueError("V117 season calendar does not match the validated 18-GP order")
    return plans


__all__ = ["build_season_plans_v117"]
