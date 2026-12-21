"""V152 — controlled experimental Ferrari driver chrono comparison on Australia.

Uses the existing V86/V40/V41 physical race prototype without changing it.
All three Ferrari drivers receive identical car base, circuit, tyres, fuel,
crew, pit timing and weather. Other official drivers are held well behind to
satisfy the 18-car engine contract and do not contest the Ferrari trio.
Results are exploratory because V40/V41 calibration seeds are not frozen.
"""
from __future__ import annotations

from statistics import mean
from typing import Any

from V114.f1_new_game_setup_v114 import load_official_roster_v114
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


def build_ferrari_driver_chrono_experiment_v152() -> dict[str, Any]:
    profiles = load_driver_profiles_v116()
    ferrari = [p for p in profiles if p.team == "Ferrari"]
    if len(ferrari) != 3:
        raise ValueError(f"Expected three Ferrari drivers, found {len(ferrari)}")

    cars = []
    for index, profile in enumerate(profiles, 1):
        # Ferrari trio shares one identical reference car. The other 15
        # official cars are deliberately placed 10 s/lap behind, so they
        # cannot influence the Ferrari trio's position-dependent decisions.
        base = AUSTRALIA_BASE_CAR_S if profile.team == "Ferrari" else AUSTRALIA_BASE_CAR_S + 10.0
        cars.append(RaceCarV86(
            car_id=f"CAR-{index:02d}",
            profile=profile,
            base_lap_time_s=base,
            initial_fuel_kg=40.0,
            starting_compound="Medium",
            crew_skill=70,
            pace_variation_s=0.0,
        ))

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
    for profile in ferrari:
        driver_laps = sorted(
            (row for row in result.lap_standings if row.driver == profile.driver),
            key=lambda row: row.lap,
        )
        if len(driver_laps) != RACE_LAPS:
            raise ValueError(f"Incomplete lap sample for {profile.driver}")
        times = [float(row.last_lap_s) for row in driver_laps]
        rows.append({
            "driver": profile.driver,
            "team": profile.team,
            "official_attributes": {
                key: int(getattr(profile, key)) for key in (
                    "setup", "overtaking", "defense", "qualifying", "risk",
                    "tyre_management", "fast_corner", "slow_corner", "tactics",
                    "pressure", "dry", "wet",
                )
            },
            "lap_times_s": times,
            "mean_10_laps_s": mean(times),
            "mean_laps_1_to_5_s": mean(times[:5]),
            "mean_laps_6_to_10_s": mean(times[5:]),
            "elapsed_10_laps_s": sum(times),
            "pit_stops": driver_laps[-1].pit_stops,
        })

    rows.sort(key=lambda row: row["mean_10_laps_s"])
    fastest = rows[0]["mean_10_laps_s"]
    for row in rows:
        row["delta_to_fastest_s_per_lap"] = row["mean_10_laps_s"] - fastest
        row["delta_to_fastest_over_10_laps_s"] = row["elapsed_10_laps_s"] - rows[0]["elapsed_10_laps_s"]

    return {
        "version": "V152",
        "grand_prix": "Australia — Albert Park",
        "experiment": "10 laps, same Ferrari car/settings/conditions, same Medium start and Hard pit at lap 5",
        "base_car_chrono_s": AUSTRALIA_BASE_CAR_S,
        "drivers": rows,
        "controls": {
            "same_car_base_chrono": True,
            "same_circuit": "Australia simplified V116 profile",
            "same_weather": True,
            "same_initial_fuel_kg": 40.0,
            "same_starting_compound": "Medium",
            "same_pit_lap_and_compound": "lap 5 to Hard",
            "same_crew_skill": 70,
            "pace_variation_s": 0.0,
            "other_15_official_drivers_held_10s_per_lap_behind": True,
        },
        "interpretation": "Observed lap-time differences from the existing V51 decisions and V40/V41 tyre/fuel/engine physics only; no new seconds-per-rating coefficient was invented.",
        "calibration_status": "EXPLORATORY_NOT_FROZEN",
        "production_changes": False,
    }


__all__ = ["build_ferrari_driver_chrono_experiment_v152"]
