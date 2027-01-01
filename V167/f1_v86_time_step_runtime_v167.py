"""V167 — time-step motion diagnostics around the V86 race runtime.
V86 and parameterized V161 clocks remain separate. No causal force/tyre/engine
coupling is claimed, and no dynamics are inferred from lap times.
"""
from __future__ import annotations
from dataclasses import dataclass
from math import isfinite
from typing import Mapping, Sequence
from f1_integrated_race_engine_v86 import RaceCarV86, RaceConfigV86, RaceResultV86
from f1_time_step_motion_engine_v161 import MotionRunV161
from f1_v86_motion_contract_v166 import V86MotionLinkedResultV166, simulate_v86_with_motion_v166
from V451.time_step_four_wheel_runtime_adapter_v451 import (
    RuntimeWheelAuditV451, audit_time_step_four_wheel_limits_v451,
)

@dataclass(frozen=True)
class VehicleKinematicsV167:
    car_id: str
    distance_m: float
    speed_kmh: float
    acceleration_mps2: float
    throttle_pct: float
    brake_pct: float
    lateral_error_m: float
    completed_laps: int

@dataclass(frozen=True)
class TimeStepFrameV167:
    timestamp_s: float
    vehicles: Mapping[str, VehicleKinematicsV167]

@dataclass(frozen=True)
class V86TimeStepResultV167:
    race_result: RaceResultV86
    linked_result: V86MotionLinkedResultV166
    frames: tuple[TimeStepFrameV167, ...]
    car_ids: tuple[str, ...]
    circuit_length_m: float
    timestep_s: float
    motion_clock_status: str
    physics_coupling_status: str
    provenance: str
    wheel_track_audit: RuntimeWheelAuditV451 | None = None
    wheel_track_audit_status: str = "NOT_CONFIGURED"

def _validate_motion(run: MotionRunV161, expected_ids: set[str], expected_length: float) -> None:
    if run.provenance != "SIMULATION_GENERATED":
        raise ValueError("V167 accepts only explicitly simulated motion in this release")
    if abs(run.circuit_length_m - expected_length) > 0.5:
        raise ValueError("V167 motion circuit length does not match V86 circuit")
    if not run.frames:
        raise ValueError("V167 motion run must contain frames")
    if not isfinite(run.dt_s) or not 0 < run.dt_s <= 0.25:
        raise ValueError("V167 timestep must be in (0, 0.25]")
    previous = None
    for frame in run.frames:
        if not isfinite(frame.timestamp_s) or (previous is not None and frame.timestamp_s <= previous):
            raise ValueError("V167 timestamps must be finite and strictly increasing")
        if set(frame.vehicles) != expected_ids:
            raise ValueError("Every V167 frame must contain the exact V86 car IDs")
        for state in frame.vehicles.values():
            values = (state.distance_m, state.speed_kmh, state.throttle_pct, state.brake_pct, state.lateral_error_m)
            if not all(isfinite(float(x)) for x in values):
                raise ValueError("V167 motion states must be finite")
            if state.speed_kmh < 0 or not 0 <= state.throttle_pct <= 100 or not 0 <= state.brake_pct <= 100:
                raise ValueError("V167 speed and pedal states are outside valid ranges")
        previous = frame.timestamp_s

def simulate_v86_time_step_v167(
    cars: Sequence[RaceCarV86], config: RaceConfigV86, motion_run: MotionRunV161,
    *, wheel_audit_config: Mapping[str, object] | None = None,
) -> V86TimeStepResultV167:
    """Run V86 and enrich its separately-clocked motion stream with kinematics.

    Acceleration is a finite difference of successive V161 speeds. Absolute
    distance is reconstructed only by integrating supplied speeds over V161
    timestamps; it is never reconstructed from V86 lap times.
    """
    expected_ids = {car.car_id for car in cars}
    if len(expected_ids) != 18 or len(cars) != 18:
        raise ValueError("V167 requires the exact 18-car V86 grid")
    length_m = config.circuit.lap_distance_km * 1000.0
    _validate_motion(motion_run, expected_ids, length_m)
    linked = simulate_v86_with_motion_v166(cars, config, motion_run)
    previous_speed: dict[str, float] = {}
    absolute_distance: dict[str, float] = {}
    completed_laps: dict[str, int] = {cid: 0 for cid in expected_ids}
    frames: list[TimeStepFrameV167] = []
    previous_time = None
    for source_frame in motion_run.frames:
        t = source_frame.timestamp_s
        dt = 0.0 if previous_time is None else t - previous_time
        vehicles = {}
        for cid, state in source_frame.vehicles.items():
            speed_mps = state.speed_kmh / 3.6
            if cid not in absolute_distance:
                absolute_distance[cid] = state.distance_m
                acceleration = 0.0
            else:
                prior_speed = previous_speed[cid] / 3.6
                acceleration = 0.0 if dt <= 0 else (speed_mps - prior_speed) / dt
                absolute_distance[cid] += (prior_speed + speed_mps) * 0.5 * dt
                completed_laps[cid] = int(absolute_distance[cid] // length_m)
            vehicles[cid] = VehicleKinematicsV167(cid, round(absolute_distance[cid], 4), state.speed_kmh,
                round(acceleration, 6), state.throttle_pct, state.brake_pct, state.lateral_error_m, completed_laps[cid])
            previous_speed[cid] = state.speed_kmh
        frames.append(TimeStepFrameV167(t, vehicles))
        previous_time = t
    wheel_audit = None
    wheel_audit_status = "NOT_CONFIGURED"
    if wheel_audit_config is not None:
        required = {
            "track", "targets_by_car", "max_lateral_speed_mps_by_car",
            "attacker_id", "defender_id", "vehicle_length_m_by_car",
            "vehicle_width_m_by_car", "wheelbase_m_by_car",
            "axle_track_width_m_by_car",
        }
        if set(wheel_audit_config) != required:
            raise ValueError("V167 wheel audit config must provide exactly the required geometry and vehicle inputs")
        wheel_audit = audit_time_step_four_wheel_limits_v451(
            motion_run, **wheel_audit_config,
        )
        wheel_audit_status = wheel_audit.status
    return V86TimeStepResultV167(linked.race_result, linked, tuple(frames), tuple(sorted(expected_ids)),
        length_m, motion_run.dt_s, "INDEPENDENT_PARAMETERIZED_MOTION_CLOCK",
        "NO_CAUSAL_V86_FORCE_TYRE_OR_ENGINE_COUPLING", motion_run.provenance,
        wheel_audit, wheel_audit_status)

__all__ = ["VehicleKinematicsV167", "TimeStepFrameV167", "V86TimeStepResultV167", "simulate_v86_time_step_v167"]
