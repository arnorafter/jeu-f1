"""V163 — executable bridge from V161 motion to V92 detection and V155 resolution.

This is an orchestration layer, not a new physics model. It preserves the
simulation provenance and requires explicit track, car, window, and driver
inputs. It never uses lap standings to invent intra-lap movement.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Sequence, Mapping

from V160.f1_physical_motion_bridge_v160 import (
    PhysicalMotionBridgeV160, to_v92_samples_v160,
)
from V161.f1_time_step_motion_engine_v161 import (
    CarDynamicsV161, TrackProfileV161, MotionRunV161,
    simulate_motion_v161, to_v160_frames_v161,
)
from V92.f1_intralap_window_detector_v92 import (
    PassWindowV92, WindowCrossingV92, detect_window_crossings_v92,
)
from V155.f1_geometric_duel_resolution_v155 import (
    DriverDuelContextV155, PassingWindowGeometryV155,
    GeometricDuelResultV155, resolve_geometric_duels_v155,
)


@dataclass(frozen=True)
class DuelPipelineResultV163:
    motion_run: MotionRunV161
    telemetry_sample_count: int
    provenance: str
    detected_opportunities: tuple[WindowCrossingV92, ...]
    resolved_duels: tuple[GeometricDuelResultV155, ...]


def run_duel_pipeline_v163(
    circuit: str,
    track: TrackProfileV161,
    cars: Sequence[CarDynamicsV161],
    opportunities: Sequence[PassWindowV92],
    duel_windows: Sequence[PassingWindowGeometryV155],
    driver_context: Mapping[str, DriverDuelContextV155],
    *,
    duration_s: float,
    dt_s: float = 0.05,
) -> DuelPipelineResultV163:
    """Run V161 -> V160 -> V92 -> V155 on one synchronized 18-car session."""
    if not circuit or not circuit.strip():
        raise ValueError("Circuit name is required")
    if len(cars) != 18 or len({c.car_id for c in cars}) != 18:
        raise ValueError("V163 requires exactly 18 unique cars")
    ids = tuple(c.car_id for c in cars)
    if set(driver_context) != set(ids):
        raise ValueError("Driver context must cover exactly the 18 cars")

    motion = simulate_motion_v161(track, cars, duration_s=duration_s, dt_s=dt_s)
    frames = to_v160_frames_v161(motion)
    bridge = PhysicalMotionBridgeV160(
        ids, track.length, {c.car_id: c.initial_distance_m for c in cars})
    for frame in frames:
        bridge.push(frame)
    bridged = bridge.finish()
    samples = to_v92_samples_v160(bridged)

    crossings = detect_window_crossings_v92(
        circuit, samples, opportunities,
        race_laps=max(s.lap for s in samples))
    duels = resolve_geometric_duels_v155(
        circuit, samples, duel_windows, driver_context,
        race_laps=max(s.lap for s in samples),
        source=bridged.provenance,
    )
    return DuelPipelineResultV163(
        motion, len(samples), bridged.provenance,
        tuple(crossings), tuple(duels),
    )


__all__ = ["DuelPipelineResultV163", "run_duel_pipeline_v163"]
