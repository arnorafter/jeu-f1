"""V154 — component-level reading of the V153 full-grid driver experiment.

This is an observational diagnostic of the existing V86 race response. It
separates recorded lap times, driver decision modes, tyre wear and integrated
physics deltas without asserting causality or changing production parameters.
"""
from __future__ import annotations

from collections import Counter
from typing import Any

from V116.f1_simplified_engine_inputs_v116 import (
    build_simplified_circuit_profile_v116,
    load_driver_profiles_v116,
)
from V86.f1_integrated_race_engine_v86 import (
    PitPlanV86,
    RaceCarV86,
    RaceConfigV86,
    simulate_integrated_race_v86,
)

AUSTRALIA_BASE_CAR_S = 74.9546706093293
RACE_LAPS = 10
PIT_LAP = 5


def build_driver_response_decomposition_v154() -> dict[str, Any]:
    """Run the same seeded V153 setup and expose recorded per-driver components."""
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
    plans = tuple(PitPlanV86(PIT_LAP, car.car_id, "Hard") for car in cars)
    config = RaceConfigV86(
        race_laps=RACE_LAPS,
        circuit=build_simplified_circuit_profile_v116("Australia"),
        pit_lane_loss_s=0.0,
        pit_plans=plans,
        seed=20261221,
        require_two_slick_compounds=True,
    )
    result = simulate_integrated_race_v86(cars, config)

    rows: list[dict[str, Any]] = []
    for car in cars:
        driver = car.profile.driver
        laps = sorted(
            (row for row in result.lap_standings if row.car_id == car.car_id),
            key=lambda row: row.lap,
        )
        ledger = sorted(
            (row for row in result.physics_ledger if row.car_id == car.car_id),
            key=lambda row: row.lap,
        )
        decisions = sorted(
            (row for row in result.decisions if row.car_id == car.car_id),
            key=lambda row: row.lap,
        )
        if not (len(laps) == len(ledger) == len(decisions) == RACE_LAPS):
            raise ValueError(f"Incomplete V154 telemetry for {driver}")

        lap_times = [float(row.last_lap_s) for row in laps]
        modes = Counter(row.driving_mode for row in decisions)
        rows.append({
            "driver": driver,
            "team": car.profile.team,
            "elapsed_10_laps_s": round(sum(lap_times), 6),
            "lap_times_s": lap_times,
            "final_position": int(next(
                row.position for row in result.final_standings
                if row.car_id == car.car_id
            )),
            "driver_attributes": {
                key: int(getattr(car.profile, key)) for key in (
                    "setup", "overtaking", "defense", "qualifying", "risk",
                    "tyre_management", "fast_corner", "slow_corner", "tactics",
                    "pressure", "dry", "wet",
                )
            },
            "driving_mode_laps": {
                mode: int(modes.get(mode, 0))
                for mode in ("ATTACK", "PRESERVE", "DEFEND", "NORMAL")
            },
            "mean_position_before_lap": round(
                sum(row.position_before_lap for row in decisions) / RACE_LAPS, 4
            ),
            "integrated_physics_delta_sum_s": round(
                sum(row.tyre_physics_delta_s for row in ledger), 6
            ),
            "tyre_wear_delta": round(
                ledger[-1].tyre_wear_after - ledger[0].tyre_wear_before, 8
            ),
            "final_weighted_engine_health": round(
                float(ledger[-1].weighted_engine_health), 6
            ),
            "pit_stops": int(laps[-1].pit_stops),
        })

    rows.sort(key=lambda row: row["elapsed_10_laps_s"])
    for rank, row in enumerate(rows, 1):
        row["rank"] = rank
        row["delta_to_fastest_over_10_laps_s"] = round(
            row["elapsed_10_laps_s"] - rows[0]["elapsed_10_laps_s"], 6
        )

    return {
        "version": "V154",
        "grand_prix": "Australia — Albert Park",
        "source_experiment": "V153",
        "sample": {
            "drivers": len(rows),
            "laps_per_driver": RACE_LAPS,
            "total_driver_laps": len(rows) * RACE_LAPS,
            "seed": 20261221,
            "base_lap_time_s": AUSTRALIA_BASE_CAR_S,
            "fuel_kg": 40.0,
            "tyres": "Medium start; common Hard stop on lap 5",
            "crew_skill": 70,
            "pace_variation_s": 0.0,
        },
        "drivers": rows,
        "interpretation": (
            "Observed decomposition of the existing full-grid simulation. "
            "Traffic, relative position and driver decisions remain coupled; "
            "these measurements are not isolated causal driver effects."
        ),
        "calibration_status": "EXPLORATORY_NOT_FROZEN",
        "production_changes": False,
        "frozen_rules_changed": False,
    }


__all__ = ["build_driver_response_decomposition_v154"]
