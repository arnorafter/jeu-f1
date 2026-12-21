"""V153 — full-grid controlled driver chrono experiment on Australia.

All 18 official drivers receive the same reference car and race inputs.
This is a research-only comparison using existing V86/V40/V41 behaviour;
it does not introduce or freeze any driver-rating-to-seconds coefficient.
"""
from __future__ import annotations

from typing import Any

from V116.f1_simplified_engine_inputs_v116 import (
    build_simplified_circuit_profile_v116,
    load_driver_profiles_v116,
)
from V86.f1_integrated_race_engine_v86 import (
    PitPlanV86, RaceCarV86, RaceConfigV86, simulate_integrated_race_v86,
)

AUSTRALIA_BASE_CAR_S = 74.9546706093293
RACE_LAPS = 10
PIT_LAP = 5


def build_full_grid_driver_chrono_experiment_v153() -> dict[str, Any]:
    profiles = load_driver_profiles_v116()
    if len(profiles) != 18:
        raise ValueError(f"Expected 18 official drivers, found {len(profiles)}")

    cars = [
        RaceCarV86(
            car_id=f"CAR-{index:02d}",
            profile=profile,
            base_lap_time_s=AUSTRALIA_BASE_CAR_S,
            initial_fuel_kg=40.0,
            starting_compound="Medium",
            crew_skill=70,
            pace_variation_s=0.0,
        )
        for index, profile in enumerate(profiles, 1)
    ]
    pit_plans = tuple(
        PitPlanV86(PIT_LAP, car.car_id, "Hard") for car in cars
    )
    config = RaceConfigV86(
        race_laps=RACE_LAPS,
        circuit=build_simplified_circuit_profile_v116("Australia"),
        pit_lane_loss_s=0.0,
        pit_plans=pit_plans,
        seed=20261221,
        require_two_slick_compounds=True,
    )
    result = simulate_integrated_race_v86(cars, config)

    rows = []
    for profile in profiles:
        driver_laps = sorted(
            (row for row in result.lap_standings if row.driver == profile.driver),
            key=lambda row: row.lap,
        )
        if len(driver_laps) != RACE_LAPS:
            raise ValueError(
                f"Incomplete lap sample for {profile.driver}: {len(driver_laps)}"
            )
        lap_times = [float(row.last_lap_s) for row in driver_laps]
        rows.append({
            "driver": profile.driver,
            "team": profile.team,
            "lap_times_s": lap_times,
            "elapsed_10_laps_s": sum(lap_times),
            "pit_stops": int(driver_laps[-1].pit_stops),
            "same_car_base_chrono_s": AUSTRALIA_BASE_CAR_S,
            "official_attributes": {
                key: int(getattr(profile, key)) for key in (
                    "setup", "overtaking", "defense", "qualifying", "risk",
                    "tyre_management", "fast_corner", "slow_corner", "tactics",
                    "pressure", "dry", "wet",
                )
            },
        })

    rows.sort(key=lambda row: row["elapsed_10_laps_s"])
    fastest = rows[0]["elapsed_10_laps_s"]
    for rank, row in enumerate(rows, 1):
        row["rank"] = rank
        row["delta_to_fastest_over_10_laps_s"] = (
            row["elapsed_10_laps_s"] - fastest
        )

    return {
        "version": "V153",
        "grand_prix": "Australia — Albert Park",
        "experiment": (
            "18 official drivers, identical car base/settings/conditions, "
            "10 laps, Medium start, common Hard pit at lap 5"
        ),
        "drivers": rows,
        "controls": {
            "driver_count": 18,
            "all_same_car_base_chrono": True,
            "all_same_initial_fuel_kg": 40.0,
            "all_same_starting_compound": "Medium",
            "all_same_pit_lap_and_compound": "lap 5 to Hard",
            "all_same_crew_skill": 70,
            "pace_variation_s": 0.0,
            "seed": 20261221,
        },
        "interpretation": (
            "Full-grid observed race response under the existing V86/V40/V41 "
            "experimental physics. This is not a validated driver-rating-to-"
            "seconds conversion and must not be used to change frozen rules."
        ),
        "calibration_status": "EXPLORATORY_NOT_FROZEN",
        "production_changes": False,
    }


__all__ = ["build_full_grid_driver_chrono_experiment_v153"]
