"""V283 — isolate each official driver's observed response from grid traffic.

Research-only extension of V153/V154. Each driver receives the same reference
car and race inputs in a separate seeded run; the other 17 cars are held 10 s
per lap behind. This does not create a rating-to-seconds conversion.
"""
from __future__ import annotations

from collections import Counter
import math
from typing import Any

from V116.f1_simplified_engine_inputs_v116 import build_simplified_circuit_profile_v116, load_driver_profiles_v116
from V86.f1_integrated_race_engine_v86 import PitPlanV86, RaceCarV86, RaceConfigV86, simulate_integrated_race_v86
from V153.f1_full_grid_driver_chrono_experiment_v153 import (
    AUSTRALIA_BASE_CAR_S, PIT_LAP, RACE_LAPS,
    build_full_grid_driver_chrono_experiment_v153,
)

VERSION = "V283"
DECOY_OFFSET_S = 10.0
INITIAL_FUEL_KG = 40.0
STARTING_COMPOUND = "Medium"
PIT_COMPOUND = "Hard"
CREW_SKILL = 70
PACE_VARIATION_S = 0.0
SEED = 20261221


def run_isolated_driver_chrono_v283(target_driver: str) -> dict[str, Any]:
    profiles = load_driver_profiles_v116()
    by_name = {profile.driver: profile for profile in profiles}
    if len(profiles) != 18 or target_driver not in by_name:
        raise ValueError("V283 requires one of the official 18 drivers")
    target_profile = by_name[target_driver]
    ordered_profiles = [target_profile] + [profile for profile in profiles if profile.driver != target_driver]
    cars = []
    target_car_id = "CAR-01"
    for index, profile in enumerate(ordered_profiles, 1):
        car_id = f"CAR-{index:02d}"
        if profile.driver == target_driver:
            base = AUSTRALIA_BASE_CAR_S
        else:
            base = AUSTRALIA_BASE_CAR_S + DECOY_OFFSET_S
        cars.append(RaceCarV86(
            car_id=car_id, profile=profile, base_lap_time_s=base,
            initial_fuel_kg=INITIAL_FUEL_KG, starting_compound=STARTING_COMPOUND,
            crew_skill=CREW_SKILL, pace_variation_s=PACE_VARIATION_S,
        ))
    pit_plans = tuple(PitPlanV86(PIT_LAP, car.car_id, PIT_COMPOUND) for car in cars)
    config = RaceConfigV86(
        race_laps=RACE_LAPS,
        circuit=build_simplified_circuit_profile_v116("Australia"),
        pit_lane_loss_s=0.0, pit_plans=pit_plans, seed=SEED,
        require_two_slick_compounds=True,
    )
    result = simulate_integrated_race_v86(cars, config)
    laps = sorted((row for row in result.lap_standings if row.car_id == target_car_id), key=lambda row: row.lap)
    ledger = sorted((row for row in result.physics_ledger if row.car_id == target_car_id), key=lambda row: row.lap)
    decisions = sorted((row for row in result.decisions if row.car_id == target_car_id), key=lambda row: row.lap)
    if not (len(laps) == len(ledger) == len(decisions) == RACE_LAPS):
        raise ValueError(f"V283 incomplete isolated sample for {target_driver}")
    finish = next(row for row in result.final_standings if row.car_id == target_car_id)
    modes = Counter(row.driving_mode for row in decisions)
    profile = by_name[target_driver]
    elapsed = sum(float(row.last_lap_s) for row in laps)
    return {
        "driver": profile.driver, "team": profile.team,
        "elapsed_10_laps_s": round(elapsed, 6),
        "lap_times_s": [float(row.last_lap_s) for row in laps],
        "finish_position": int(finish.position),
        "driver_attributes": {
            key: int(getattr(profile, key)) for key in (
                "setup", "overtaking", "defense", "qualifying", "risk",
                "tyre_management", "fast_corner", "slow_corner", "tactics",
                "pressure", "dry", "wet",
            )
        },
        "driving_mode_laps": {
            mode: int(modes.get(mode, 0)) for mode in ("ATTACK", "PRESERVE", "DEFEND", "NORMAL")
        },
        "integrated_physics_delta_sum_s": round(sum(row.tyre_physics_delta_s for row in ledger), 6),
        "tyre_wear_delta": round(ledger[-1].tyre_wear_after - ledger[0].tyre_wear_before, 8),
        "final_weighted_engine_health": round(float(ledger[-1].weighted_engine_health), 6),
        "pit_stops": int(laps[-1].pit_stops),
        "control": {
            "target_base_chrono_s": AUSTRALIA_BASE_CAR_S,
            "decoy_base_chrono_s": AUSTRALIA_BASE_CAR_S + DECOY_OFFSET_S,
            "decoy_offset_s_per_lap": DECOY_OFFSET_S,
            "fuel_kg": INITIAL_FUEL_KG,
            "tyres": "Medium start; common Hard stop on lap 5",
            "crew_skill": CREW_SKILL, "pace_variation_s": PACE_VARIATION_S,
            "seed": SEED,
        },
        "calibration_status": "EXPLORATORY_NOT_FROZEN",
    }


def build_isolated_driver_chrono_experiment_v283() -> dict[str, Any]:
    profiles = load_driver_profiles_v116()
    if len(profiles) != 18:
        raise ValueError(f"V283 expected 18 official drivers, found {len(profiles)}")
    full_grid = build_full_grid_driver_chrono_experiment_v153()
    full_grid_by_name = {row["driver"]: row for row in full_grid["drivers"]}
    rows = []
    for profile in profiles:
        isolated = run_isolated_driver_chrono_v283(profile.driver)
        comparison = full_grid_by_name[profile.driver]
        isolated["full_grid_v153_elapsed_10_laps_s"] = comparison["elapsed_10_laps_s"]
        isolated["isolated_minus_full_grid_s"] = round(
            isolated["elapsed_10_laps_s"] - comparison["elapsed_10_laps_s"], 6
        )
        rows.append(isolated)
    rows.sort(key=lambda row: row["elapsed_10_laps_s"])
    fastest = rows[0]["elapsed_10_laps_s"]
    for rank, row in enumerate(rows, 1):
        row["isolated_rank"] = rank
        row["delta_to_fastest_over_10_laps_s"] = round(row["elapsed_10_laps_s"] - fastest, 6)
    return {
        "version": VERSION,
        "grand_prix": "Australia — Albert Park",
        "experiment": "18 separate seeded runs; one target driver on the reference car, 17 decoy cars held 10 s/lap behind",
        "sample": {"driver_count": 18, "laps_per_driver": RACE_LAPS, "total_isolated_driver_laps": 18 * RACE_LAPS},
        "comparison_source": "V153 full-grid controlled experiment",
        "drivers": rows,
        "interpretation": (
            "V283 reduces grid-traffic coupling for the target driver and compares the observed result with V153. "
            "The isolated/full-grid delta is an interaction diagnostic, not a causal driver coefficient or a "
            "validated rating-to-seconds conversion. V40/V41 physics remains exploratory."
        ),
        "calibration_status": "EXPLORATORY_NOT_FROZEN",
        "production_changes": False,
        "frozen_rules_changed": False,
    }


__all__ = ["run_isolated_driver_chrono_v283", "build_isolated_driver_chrono_experiment_v283"]
