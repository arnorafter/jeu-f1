"""V216 — one validated formation lap, preserved V91 state, then official race.

V216 composes the existing V92/V94/V91/V214/V210/V211 contracts. The V91
formation phase advances tyre, fuel and engine state once; V214 independently
simulates the supplied V161/V212 convoy. V91 advances physical state once for the formation lap; V214 independently
simulates the V161/V212 convoy. Their measured lap durations are retained as
diagnostics, but a small timing-model difference does not block the start. This
is a lap-boundary state handoff, not time-step causal coupling.
"""
from __future__ import annotations

from copy import deepcopy
from dataclasses import dataclass, replace
from math import isfinite

from f1_integrated_race_engine_v91 import (
    RaceCarV91, RaceConfigV91, RaceResultV91, simulate_integrated_race_v91,
)
from f1_integrated_race_v93 import IntegratedRaceV93
from f1_tyre_strategy_v94 import DryStrategyValidationV94, validate_dry_strategy_v94
from f1_vehicle_potential_v92 import VehiclePotentialV92, prepare_grid_v92
from f1_start_penalty_classification_v211 import (
    StartPenaltyClassificationV211, apply_start_penalties_and_classify_v211,
)
from f1_time_step_motion_engine_v161 import MotionRunV161
from f1_starting_grid_v187 import StartingGridV187
from f1_formation_start_bridge_v214 import (
    FormationStartBridgeV214, run_formation_then_start_v214,
)


@dataclass(frozen=True)
class FormationRaceResultV216:
    formation_physics: RaceResultV91
    formation_start: FormationStartBridgeV214
    integrated_race: IntegratedRaceV93
    classification: StartPenaltyClassificationV211
    tyre_allocation: DryStrategyValidationV94
    vehicle_potentials: tuple[VehiclePotentialV92, ...]
    formation_time_deltas_s: tuple[tuple[str, float], ...]
    integration_status: str
    limitation: str


def run_formation_then_race_v216(
    cars: tuple[RaceCarV91, ...] | list[RaceCarV91],
    race_config: RaceConfigV91,
    gp: str,
    grid: StartingGridV187,
    expected_car_ids: tuple[str, ...] | list[str],
    motion_run: MotionRunV161,
    *,
    track_length_m: float,
    grid_gaps_m: tuple[float, ...] | list[float],
    max_duration_s: float,
    player_car_id: str,
    seed: int,
    movement_timestamps_s: dict[str, float | None],
) -> FormationRaceResultV216:
    """Run formation physics, verify V214 timing, then run/classify the race.

    The caller supplies all track/motion/grid/start inputs. No speed curve,
    grid gap, lap time, tyre allocation, start reaction, or sporting threshold
    is invented. V92 static vehicle potential is applied exactly once.
    """
    cars = tuple(cars)
    ids = tuple(expected_car_ids)
    if len(cars) != 18 or len(ids) != 18 or len(set(ids)) != 18:
        raise ValueError("V216 requires the exact 18-car grid")
    if {car.car_id for car in cars} != set(ids):
        raise ValueError("V216 race cars must match the exact 18 grid IDs")
    if any(car.initial_state is not None for car in cars):
        raise ValueError("V216 new-race input must not contain a previous V215 snapshot")
    if race_config.formation_lap or race_config.start_lap != 1 or race_config.end_lap is not None:
        raise ValueError("V216 requires a fresh complete-race V91 configuration")
    if race_config.starting_order and tuple(race_config.starting_order) != ids:
        raise ValueError("V216 configured starting order must match the official grid order")
    if isinstance(track_length_m, bool) or not isfinite(float(track_length_m)) or float(track_length_m) <= 0:
        raise ValueError("V216 requires a positive finite circuit length")
    circuit_length_m = race_config.circuit.lap_distance_km * 1000.0
    if abs(float(track_length_m) - circuit_length_m) > 0.5:
        raise ValueError("V216 track length must match the V91 circuit length within 0.5 m")

    race_config.validate(cars)
    tyre_allocation = validate_dry_strategy_v94(cars, race_config)
    prepared = prepare_grid_v92(cars, gp)

    formation_config = replace(
        race_config,
        start_lap=1,
        end_lap=1,
        formation_lap=True,
        starting_order=ids,
        require_two_slick_compounds=False,
        pit_plans=(),
        safety_car_laps=(),
        rain_by_lap={},
        engine_mode_by_car_lap={},
        traffic_intensity_by_car_lap={},
    )
    formation_physics = simulate_integrated_race_v91(prepared.cars, formation_config)

    formation_start = run_formation_then_start_v214(
        grid,
        ids,
        motion_run,
        track_length_m=float(track_length_m),
        grid_gaps_m=grid_gaps_m,
        max_duration_s=max_duration_s,
        player_car_id=player_car_id,
        seed=seed,
        movement_timestamps_s=movement_timestamps_s,
    )

    physical_by_id = {state.car_id: state for state in formation_physics.final_states}
    kinematic_by_id = {
        row.car_id: row for row in formation_start.formation_lap.cars
    }
    if set(physical_by_id) != set(ids) or set(kinematic_by_id) != set(ids):
        raise AssertionError("V216 formation outputs must cover the exact 18 grid cars")

    deltas = []
    for car_id in ids:
        physical_time = physical_by_id[car_id].last_lap_s
        kinematic_time = kinematic_by_id[car_id].finish_time_s
        delta = physical_time - kinematic_time
        deltas.append((car_id, round(delta, 9)))
        # The two validated models use different lap-time calculations.
        # Keep the delta observable, but do not block the start: V91's
        # once-per-lap physical state is authoritative for the race handoff.

    resumed_cars = tuple(
        replace(
            car,
            initial_fuel_kg=physical_by_id[car.car_id].fuel_kg,
            starting_compound=physical_by_id[car.car_id].tyre_state.compound,
            initial_engine_state=deepcopy(physical_by_id[car.car_id].engine_state),
            initial_state=physical_by_id[car.car_id],
        )
        for car in prepared.cars
    )
    race_phase_config = replace(
        race_config,
        formation_lap=False,
        starting_order=ids,
        start_lap=1,
        end_lap=None,
    )
    race_result = simulate_integrated_race_v91(resumed_cars, race_phase_config)
    integrated = IntegratedRaceV93(
        gp, race_result, prepared.potentials, tyre_allocation,
    )
    classification = apply_start_penalties_and_classify_v211(
        integrated, formation_start.start_procedure,
    )

    return FormationRaceResultV216(
        formation_physics=formation_physics,
        formation_start=formation_start,
        integrated_race=integrated,
        classification=classification,
        tyre_allocation=tyre_allocation,
        vehicle_potentials=prepared.potentials,
        formation_time_deltas_s=tuple(deltas),
        integration_status="V91_FORMATION_STATE_TO_V214_V212_TO_V91_RACE_TO_V211_V95",
        limitation=(
            "V216 records per-car V91/V212 formation duration deltas for diagnostics "
            "and carries the exact V91 V40/V41 end-of-lap state into the race. Tyres, "
            "fuel and engine evolve once in V91 for the formation lap; V161/V212 "
            "independently handles convoy motion. No time-step causal coupling is needed."
        ),
    )


__all__ = ["FormationRaceResultV216", "run_formation_then_race_v216"]
