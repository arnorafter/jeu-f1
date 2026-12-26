"""V225 — explicit bridge from the validated 18-car contract to V91.

Race-specific lap time, starting fuel and starting compound remain caller inputs:
they are not present in the frozen vehicle reference and must not be guessed.
"""
from __future__ import annotations

from collections.abc import Mapping, Sequence
from typing import Any

from V114.f1_new_game_setup_v114 import OFFICIAL_TEAMS
from V224.f1_vehicle_input_contract_v224 import build_vehicle_input_contract_v224

RACE_INPUT_FIELDS = ("base_lap_time_s", "initial_fuel_kg", "starting_compound")
SUPPORTED_DRY_COMPOUNDS = ("Soft", "Medium", "Hard")


def build_v91_race_grid_v225(
    race_inputs_by_driver: Mapping[str, Mapping[str, Any]],
):
    """Create the 18 V91 RaceCar objects from validated drivers + explicit race inputs."""
    from f1_driver_ai_v51 import DriverProfileV51
    from V91.f1_integrated_race_engine_v91 import RaceCarV91

    contract = build_vehicle_input_contract_v224()
    cars = contract["cars"]
    expected_ids = {car["car_id"] for car in cars}
    supplied_ids = set(race_inputs_by_driver)
    if supplied_ids != expected_ids:
        missing = sorted(expected_ids - supplied_ids)
        extra = sorted(supplied_ids - expected_ids)
        raise ValueError(f"Race inputs must cover the official 18 drivers exactly; missing={missing}, extra={extra}")

    result = []
    for car in cars:
        inputs = race_inputs_by_driver[car["car_id"]]
        if not isinstance(inputs, Mapping):
            raise ValueError(f"Race inputs for {car['car_id']} must be a mapping")
        missing_fields = [key for key in RACE_INPUT_FIELDS if key not in inputs]
        extra_fields = set(inputs) - set(RACE_INPUT_FIELDS)
        if missing_fields or extra_fields:
            raise ValueError(
                f"Invalid race inputs for {car['car_id']}; "
                f"missing={missing_fields}, extra={sorted(extra_fields)}"
            )
        lap_time = inputs["base_lap_time_s"]
        fuel = inputs["initial_fuel_kg"]
        compound = inputs["starting_compound"]
        if isinstance(lap_time, bool) or not isinstance(lap_time, (int, float)) or lap_time <= 0:
            raise ValueError(f"Invalid explicit base lap time for {car['car_id']}")
        if isinstance(fuel, bool) or not isinstance(fuel, (int, float)) or fuel <= 0:
            raise ValueError(f"Invalid explicit starting fuel for {car['car_id']}")
        if compound not in SUPPORTED_DRY_COMPOUNDS:
            raise ValueError(f"Unsupported starting compound for {car['car_id']}: {compound!r}")

        profile = DriverProfileV51.from_mapping({
            "driver": car["driver"],
            "team": car["team"],
            **car["driver_attributes"],
        })
        result.append(RaceCarV91(
            car_id=car["car_id"],
            profile=profile,
            base_lap_time_s=float(lap_time),
            initial_fuel_kg=float(fuel),
            starting_compound=compound,
        ))

    if len(result) != 18 or len({car.car_id for car in result}) != 18:
        raise ValueError("V225 must produce exactly 18 unique V91 race cars")
    if {car.profile.team for car in result} != set(OFFICIAL_TEAMS):
        raise ValueError("V225 race grid must preserve all six official teams")
    return tuple(result)


def simulate_official_grid_v225(race_inputs_by_driver, race_config):
    """Pass the fully explicit official grid into the unchanged V91 race engine."""
    from V91.f1_integrated_race_engine_v91 import simulate_integrated_race_v91
    cars = build_v91_race_grid_v225(race_inputs_by_driver)
    return simulate_integrated_race_v91(cars, race_config)


__all__ = ["RACE_INPUT_FIELDS", "build_v91_race_grid_v225", "simulate_official_grid_v225"]
