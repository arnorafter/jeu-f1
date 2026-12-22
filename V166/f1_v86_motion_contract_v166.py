"""V166 — explicit motion attachment contract for V86 race executions.

V86's current physical engine advances tyre/fuel/engine states per lap. It does
not expose acceleration, braking, throttle or position inside a lap. V166
therefore accepts a separately executed, explicitly parameterized V161 motion
run and binds it to a V86 race only after strict grid/circuit validation.

Crucially, this module does NOT claim that the external motion run is causally
or temporally synchronized with V86 lap physics. That requires native dynamic
state equations and inputs which V86 does not currently expose.
"""
from __future__ import annotations

from dataclasses import dataclass

from f1_integrated_race_engine_v86 import (
    RaceCarV86, RaceConfigV86, RaceResultV86, simulate_integrated_race_v86,
)
from f1_time_step_motion_engine_v161 import MotionRunV161
from f1_motion_run_progress_adapter_v165 import record_motion_run_v165
from f1_race_progress_stream_v157 import ProgressStreamV157


@dataclass(frozen=True)
class V86MotionLinkedResultV166:
    race_result: RaceResultV86
    progress_stream: ProgressStreamV157
    motion_snapshot_count: int
    motion_tick_count: int
    provenance: str
    linkage_status: str
    limitation: str


def simulate_v86_with_motion_v166(
    cars: tuple[RaceCarV86, ...] | list[RaceCarV86],
    config: RaceConfigV86,
    motion_run: MotionRunV161,
) -> V86MotionLinkedResultV166:
    """Run V86 and bind an independently supplied motion run without inference.

    Car IDs must match exactly and the motion circuit length must match V86's
    declared lap distance. Motion timestamps remain on their own clock and are
    never aligned to V86 elapsed_s or reconstructed from lap times.
    """
    if len(cars) != 18 or len({car.car_id for car in cars}) != 18:
        raise ValueError("V166 requires the exact 18-car V86 grid")
    expected_ids = tuple(car.car_id for car in cars)
    if set(expected_ids) != set(motion_run.frames[0].vehicles) if motion_run.frames else True:
        raise ValueError("V166 motion run must start with the exact V86 car IDs")
    expected_length_m = float(config.circuit.lap_distance_km) * 1000.0
    if abs(float(motion_run.circuit_length_m) - expected_length_m) > 0.5:
        raise ValueError("V166 motion circuit length must match the V86 circuit within 0.5 m")
    if motion_run.provenance != "SIMULATION_GENERATED":
        raise ValueError("V166 only accepts explicitly simulated motion from V161")

    # Run the existing V86 race engine unchanged. The separate motion stream is
    # attached only after its own identity and circuit contract is validated.
    race_result = simulate_integrated_race_v86(cars, config)
    motion = record_motion_run_v165(config.circuit.name, expected_ids, motion_run)
    return V86MotionLinkedResultV166(
        race_result=race_result,
        progress_stream=motion.stream,
        motion_snapshot_count=motion.snapshot_count,
        motion_tick_count=motion.tick_count,
        provenance=motion.provenance,
        linkage_status="EXTERNAL_PARAMETERIZED_MOTION_NOT_NATIVE_V86_PHYSICS",
        limitation=(
            "V86 lap-level tyre/fuel/engine physics and V161 intra-lap motion are "
            "not yet causally or temporally coupled. The motion clock is independent; "
            "no lap-time-derived positions or controls are generated."
        ),
    )


__all__ = ["V86MotionLinkedResultV166", "simulate_v86_with_motion_v166"]
