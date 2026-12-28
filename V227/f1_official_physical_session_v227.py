"""V227 — explicit end-to-end bridge: official grid -> track -> motion -> V92.

This is a technical integration layer, not a claim that the provisional motion
envelope is an empirically calibrated F1 model. Every per-car physical input
must be supplied by the caller. The provisional circuit envelope requires an
explicit opt-in. No race rules or frozen calibration values are changed.
"""
from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass
from math import isfinite
from typing import Any

from V114.f1_new_game_setup_v114 import OFFICIAL_GPS
from V224.f1_vehicle_input_contract_v224 import build_vehicle_input_contract_v224
from V223.f1_circuit_motion_profile_adapter_v223 import (
    PROVENANCE as TRACK_PROVENANCE,
    build_circuit_motion_profile_v223,
)
from V161.f1_time_step_motion_engine_v161 import (
    CarDynamicsV161,
    simulate_motion_v161,
    to_v160_frames_v161,
)
from V160.f1_physical_motion_bridge_v160 import (
    PhysicalMotionBridgeV160,
    to_v92_samples_v160,
)

DYNAMICS_FIELDS = (
    "max_accel_mps2",
    "max_brake_mps2",
    "max_speed_kmh",
    "response_s",
    "initial_speed_kmh",
    "initial_distance_m",
    "lateral_error_m",
)


@dataclass(frozen=True)
class OfficialPhysicalSessionV227:
    circuit: str
    car_ids: tuple[str, ...]
    track_length_m: float
    track_provenance: str
    track_calibration_status: str
    motion_run: Any
    bridge_result: Any
    v92_samples: tuple[Any, ...]
    provenance: str = "SIMULATION_GENERATED"


def _build_dynamics(
    dynamics_by_driver: Mapping[str, Mapping[str, Any]],
    official_car_ids: tuple[str, ...],
) -> tuple[CarDynamicsV161, ...]:
    if not isinstance(dynamics_by_driver, Mapping):
        raise ValueError("Physical dynamics must be supplied as a driver-to-values mapping")
    supplied = set(dynamics_by_driver)
    expected = set(official_car_ids)
    if supplied != expected:
        raise ValueError(
            "Physical dynamics must cover the official 18 drivers exactly; "
            f"missing={sorted(expected - supplied)}, extra={sorted(supplied - expected)}"
        )

    cars = []
    for car_id in official_car_ids:
        values = dynamics_by_driver[car_id]
        if not isinstance(values, Mapping):
            raise ValueError(f"Physical dynamics for {car_id} must be a mapping")
        missing = [field for field in DYNAMICS_FIELDS if field not in values]
        extra = set(values) - set(DYNAMICS_FIELDS)
        if missing or extra:
            raise ValueError(
                f"Invalid physical dynamics for {car_id}; "
                f"missing={missing}, extra={sorted(extra)}"
            )
        for field in DYNAMICS_FIELDS:
            value = values[field]
            if isinstance(value, bool) or not isinstance(value, (int, float)) or not isfinite(float(value)):
                raise ValueError(f"{car_id}: {field} must be a finite explicit number")
        car = CarDynamicsV161(car_id=car_id, **{key: float(values[key]) for key in DYNAMICS_FIELDS})
        car.validate()
        cars.append(car)
    return tuple(cars)


def simulate_official_physical_session_v227(
    circuit: str,
    dynamics_by_driver: Mapping[str, Mapping[str, Any]],
    *,
    duration_s: float,
    dt_s: float = 0.05,
    allow_provisional_track_profile: bool = False,
) -> OfficialPhysicalSessionV227:
    """Run all 18 official cars through V223 -> V161 -> V160 -> V92.

    V223's track speed references are provisional, not measured speed limits.
    A caller must explicitly opt in to use them for an exploratory run. Vehicle
    acceleration/braking/top-speed/response/initial-state values are never
    defaulted or derived from driver ratings or lap times.
    """
    if circuit not in OFFICIAL_GPS:
        raise ValueError(f"Circuit must be one of the 18 official Grand Prix: {circuit!r}")
    if allow_provisional_track_profile is not True:
        raise ValueError(
            "V223 track speeds are provisional; set allow_provisional_track_profile=True "
            "only for an exploratory simulation"
        )

    contract = build_vehicle_input_contract_v224()
    car_ids = tuple(car["car_id"] for car in contract["cars"])
    if len(car_ids) != 18 or len(set(car_ids)) != 18:
        raise ValueError("Official vehicle contract must contain exactly 18 unique drivers")

    dynamics = _build_dynamics(dynamics_by_driver, car_ids)
    profile = build_circuit_motion_profile_v223(circuit)
    if profile.provenance != TRACK_PROVENANCE:
        raise ValueError("Unexpected circuit profile provenance")

    motion_run = simulate_motion_v161(
        profile.track,
        dynamics,
        duration_s=duration_s,
        dt_s=dt_s,
    )
    bridge = PhysicalMotionBridgeV160(
        car_ids,
        profile.track.length,
        {car.car_id: car.initial_distance_m for car in dynamics},
    )
    for frame in to_v160_frames_v161(motion_run):
        bridge.push(frame)
    bridge_result = bridge.finish()
    v92_samples = to_v92_samples_v160(bridge_result)

    expected_samples = len(motion_run.frames) * 18
    if len(v92_samples) != expected_samples:
        raise RuntimeError(
            f"V160/V92 sample count mismatch: expected {expected_samples}, got {len(v92_samples)}"
        )
    if {sample.car_id for sample in v92_samples} != set(car_ids):
        raise RuntimeError("V160/V92 output lost one or more official drivers")

    return OfficialPhysicalSessionV227(
        circuit=circuit,
        car_ids=car_ids,
        track_length_m=profile.track.length,
        track_provenance=profile.provenance,
        track_calibration_status="PROVISIONAL_EXPLORATORY_ONLY",
        motion_run=motion_run,
        bridge_result=bridge_result,
        v92_samples=v92_samples,
    )


def build_physical_session_readiness_v227() -> dict[str, Any]:
    """Report which required physical inputs still need approved real values."""
    contract = build_vehicle_input_contract_v224()
    return {
        "version": "V227",
        "official_driver_count": contract["car_count"],
        "official_team_count": contract["team_count"],
        "official_circuit_count": len(OFFICIAL_GPS),
        "vehicle_dynamics_required_per_driver": list(DYNAMICS_FIELDS),
        "vehicle_dynamics_status": "CALLER_SUPPLIED_AND_FAIL_CLOSED",
        "track_profile_source": "V223",
        "track_profile_status": "PROVISIONAL_DISTRIBUTION_ONLY",
        "pipeline": ["V223 track profile", "V161 synchronized motion", "V160 progress bridge", "V92 intra-lap telemetry"],
        # This readiness flag is scoped to the optional V161 physical-motion session.
        # It must never be used to gate the separate V91/V92/V103 lap-based season.
        "readiness_scope": "V161_PHYSICAL_MOTION_SESSION_ONLY",
        "physical_session_production_ready": False,
        "production_ready": False,
        "lap_based_season_status": contract["lap_based_season_status"],
        "time_step_motion_required_for_lap_based_season": False,
        "motion_is_optional_for_lap_based_season": True,
        "lap_based_season_pipeline": ["V117 season plans", "V225 official grid", "V91/V92/V103"],
        "remaining_approval": [
            "Approve traceable acceleration, braking, maximum-speed and response values for all 18 game cars.",
            "Replace provisional category speed envelopes with validated circuit speed profiles.",
            "Validate lateral trajectories and track-width geometry before enabling geometric passing decisions.",
            "Connect V92/V155 passing-window resolution to a validated race-control event loop; this module only emits V92-compatible samples.",
            "Keep V91 lap-time race simulation and V161 motion simulation as distinct engines until a validated shared race-state contract exists.",
        ],
        "frozen_rules_changed": False,
        "frozen_calibration_changed": False,
    }


__all__ = [
    "DYNAMICS_FIELDS",
    "OfficialPhysicalSessionV227",
    "simulate_official_physical_session_v227",
    "build_physical_session_readiness_v227",
]
