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
    """Run V161 -> V160 -> V92 -> V155 for detected 18-car session duels only."""
    if not circuit or not circuit.strip():
        raise ValueError("Circuit name is required")
    if len(cars) != 18 or len({c.car_id for c in cars}) != 18:
        raise ValueError("V163 requires exactly 18 unique cars")
    ids = tuple(c.car_id for c in cars)
    if set(driver_context) != set(ids):
        raise ValueError("Driver context must cover exactly the 18 cars")
    if any(window.circuit != circuit for window in opportunities):
        raise ValueError("Every V92 opportunity must belong to the selected circuit")
    geometry_by_id = {window.window_id: window for window in duel_windows}
    if len(geometry_by_id) != len(duel_windows):
        raise ValueError("V155 duel-window IDs must be unique")
    if any(not window_id for window_id in geometry_by_id):
        raise ValueError("V155 duel-window IDs must be non-empty")

    motion = simulate_motion_v161(track, cars, duration_s=duration_s, dt_s=dt_s)
    if motion.provenance != "SIMULATION_GENERATED":
        raise ValueError("V161 motion provenance is not recognized")
    frames = to_v160_frames_v161(motion)
    bridge = PhysicalMotionBridgeV160(
        ids, track.length, {c.car_id: c.initial_distance_m for c in cars})
    for frame in frames:
        bridge.push(frame)
    bridged = bridge.finish()
    samples = to_v92_samples_v160(bridged)

    race_laps = max(sample.lap for sample in samples)
    crossings = detect_window_crossings_v92(
        circuit, samples, opportunities, race_laps=race_laps,
    )

    # V155 must only evaluate the exact car pair and lap already detected by V92.
    # This prevents a geometric crossing elsewhere in the data from being
    # reported as a duel when no V92 opportunity was actually detected.
    resolved = []
    for crossing in crossings:
        geometry = geometry_by_id.get(crossing.window_id)
        if geometry is None:
            raise ValueError(
                f"V92 opportunity {crossing.window_id} has no matching V155 geometry"
            )
        pair_samples = tuple(
            sample for sample in samples
            if sample.lap == crossing.lap
            and sample.car_id in {crossing.attacker_car_id, crossing.defender_car_id}
        )
        pair_context = {
            car_id: driver_context[car_id]
            for car_id in (crossing.attacker_car_id, crossing.defender_car_id)
        }
        pair_results = resolve_geometric_duels_v155(
            circuit, pair_samples, [geometry], pair_context,
            race_laps=crossing.lap, source=bridged.provenance,
        )
        for duel in pair_results:
            if (duel.attacker_car_id != crossing.attacker_car_id
                    or duel.defender_car_id != crossing.defender_car_id):
                raise ValueError("V155 geometric order conflicts with the V92 detected pair")
            resolved.append(duel)

    return DuelPipelineResultV163(
        motion, len(samples), bridged.provenance,
        tuple(crossings), tuple(resolved),
    )


__all__ = ["DuelPipelineResultV163", "run_duel_pipeline_v163"]
