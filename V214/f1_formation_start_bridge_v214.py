"""V214 — explicit bridge from V161 motion samples through V212 to V210 start.

This composes existing contracts without claiming hidden V91 state coupling:
V161 supplies explicit synchronized speed samples; V212 simulates the one-lap
formation; V210 may evaluate the standing start only after that lap completes.
"""
from __future__ import annotations

from dataclasses import dataclass
from math import isfinite
from typing import Mapping, Sequence

from f1_time_step_motion_engine_v161 import MotionRunV161
from f1_formation_lap_kinematics_v212 import (
    FormationLapResultV212,
    simulate_formation_lap_v212,
)
from f1_starting_grid_v187 import StartingGridV187
from f1_start_procedure_v210 import (
    StartProcedureResultV210,
    evaluate_start_v210,
)


@dataclass(frozen=True)
class FormationStartBridgeV214:
    formation_lap: FormationLapResultV212
    start_procedure: StartProcedureResultV210
    motion_provenance: str
    bridge_status: str
    limitation: str


def _validate_motion_run(
    motion_run: MotionRunV161,
    expected_ids: set[str],
    track_length_m: float,
) -> None:
    if motion_run.provenance != "SIMULATION_GENERATED":
        raise ValueError("V214 accepts only explicitly simulated V161 motion")
    if not isfinite(float(motion_run.circuit_length_m)) or abs(
        float(motion_run.circuit_length_m) - track_length_m
    ) > 0.5:
        raise ValueError("V214 motion circuit length must match the formation circuit")
    if not isfinite(float(motion_run.dt_s)) or not 0 < motion_run.dt_s <= 0.25:
        raise ValueError("V214 motion timestep must be in (0, 0.25]")
    if len(motion_run.frames) < 2:
        raise ValueError("V214 requires at least two synchronized motion frames")

    previous_time = None
    for frame in motion_run.frames:
        if not isfinite(float(frame.timestamp_s)):
            raise ValueError("V214 motion timestamps must be finite")
        if previous_time is None and abs(frame.timestamp_s) > 1e-9:
            raise ValueError("V214 motion clock must start at zero")
        if previous_time is not None and abs(
            (frame.timestamp_s - previous_time) - motion_run.dt_s
        ) > 1e-6:
            raise ValueError("V214 motion frames must use the declared fixed timestep")
        if set(frame.vehicles) != expected_ids:
            raise ValueError("Every V214 motion frame must contain the exact 18 grid cars")
        for car_id, state in frame.vehicles.items():
            speed = float(state.speed_kmh)
            if not isfinite(speed) or speed <= 0:
                raise ValueError(f"V214 requires a positive finite speed for {car_id}")
        previous_time = frame.timestamp_s


def run_formation_then_start_v214(
    grid: StartingGridV187,
    expected_car_ids: Sequence[str],
    motion_run: MotionRunV161,
    *,
    track_length_m: float,
    grid_gaps_m: Sequence[float],
    max_duration_s: float,
    player_car_id: str,
    seed: int,
    movement_timestamps_s: Mapping[str, float | None],
) -> FormationStartBridgeV214:
    """Run a supplied V161 motion profile through V212, then unlock V210.

    No speed curve, grid gap, track length, tyre state, fuel state or engine
    state is generated here. The caller must supply the complete V161 run and
    all 17 approved/selected grid gaps. V91 remains a separate lap-physics
    clock until its engine exposes a causal time-step state API.
    """
    ids = tuple(expected_car_ids)
    grid.validate(ids)
    order = tuple(slot.car_id for slot in sorted(grid.slots, key=lambda x: x.position))
    if order != ids:
        raise ValueError("V214 expected car IDs must be supplied in exact starting-grid order")
    if player_car_id not in set(ids):
        raise ValueError("V214 player car must belong to the exact 18-car grid")
    if set(movement_timestamps_s) != set(ids):
        raise ValueError("V214 movement timestamps must cover the exact 18 grid cars")

    if isinstance(track_length_m, bool) or not isfinite(float(track_length_m)) or float(track_length_m) <= 0:
        raise ValueError("V214 requires a positive finite authoritative circuit length")
    track_length_m = float(track_length_m)
    _validate_motion_run(motion_run, set(ids), track_length_m)

    speed_samples = {
        car_id: tuple(frame.vehicles[car_id].speed_kmh / 3.6 for frame in motion_run.frames)
        for car_id in ids
    }
    formation = simulate_formation_lap_v212(
        order,
        track_length_m=track_length_m,
        grid_gaps_m=grid_gaps_m,
        speed_samples_mps=speed_samples,
        time_step_s=motion_run.dt_s,
        max_duration_s=max_duration_s,
    )
    if len(formation.cars) != 18 or formation.car_order != order:
        raise AssertionError("V214 formation result did not preserve the official 18-car grid")

    # V210 itself verifies COMPLETED before creating the standing-start sequence.
    start = evaluate_start_v210(
        grid,
        ids,
        player_car_id=player_car_id,
        seed=seed,
        formation_lap_status="COMPLETED",
        movement_timestamps_s=movement_timestamps_s,
    )
    return FormationStartBridgeV214(
        formation_lap=formation,
        start_procedure=start,
        motion_provenance=motion_run.provenance,
        bridge_status="V161_SPEED_SAMPLES_TO_V212_FORMATION_TO_V210_START",
        limitation=(
            "V161 motion is explicitly parameterized and supplied independently. "
            "V91 tyre, fuel and engine states are not causally advanced or restored "
            "by this bridge; V91 currently exposes lap-level physics, not a synchronized "
            "time-step state API. No V91 coupling or complete race-start integration is claimed."
        ),
    )


__all__ = ["FormationStartBridgeV214", "run_formation_then_start_v214"]
