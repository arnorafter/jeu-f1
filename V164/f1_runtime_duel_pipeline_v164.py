"""V164 — consume genuine V158 runtime snapshots in the V92/V155 duel pipeline.

V164 does not generate vehicle motion. It consumes an explicit ProgressStreamV157
recorded by V158, preserves its provenance, detects measured V92 opportunities,
and resolves only those exact car pairs through V155.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Mapping, Sequence

from V157.f1_race_progress_stream_v157 import ProgressStreamV157, to_v92_samples_v157
from V92.f1_intralap_window_detector_v92 import (
    PassWindowV92, WindowCrossingV92, detect_window_crossings_v92,
)
from V155.f1_geometric_duel_resolution_v155 import (
    DriverDuelContextV155, PassingWindowGeometryV155,
    GeometricDuelResultV155, resolve_geometric_duels_v155,
)

EMPIRICALLY_VALIDATED_WINDOW_STATUS = "EMPIRICALLY_VALIDATED"


@dataclass(frozen=True)
class RuntimeDuelResultV164:
    circuit: str
    provenance: str
    input_tick_count: int
    telemetry_sample_count: int
    detected_opportunities: tuple[WindowCrossingV92, ...]
    resolved_duels: tuple[GeometricDuelResultV155, ...]


def resolve_runtime_duels_v164(
    circuit: str,
    stream: ProgressStreamV157,
    opportunities: Sequence[PassWindowV92],
    duel_windows: Sequence[PassingWindowGeometryV155],
    driver_context: Mapping[str, DriverDuelContextV155],
    *,
    max_sample_gap_s: float = 0.75,
    max_lateral_error_m: float = 12.0,
    minimum_speed_kmh: float = 20.0,
    allow_unvalidated_windows: bool = False,
) -> RuntimeDuelResultV164:
    """Resolve duels from V158 runtime data; unvalidated windows are rejected by default.

    ``allow_unvalidated_windows`` is a test/research-only escape hatch. It must
    never be enabled for production race classification.
    """
    if not circuit or not circuit.strip():
        raise ValueError("V164 circuit name is required")
    stream.validate()
    if stream.circuit != circuit:
        raise ValueError("V164 stream circuit does not match the selected circuit")
    ids = set(stream.car_ids)
    if set(driver_context) != ids:
        raise ValueError("V164 driver context must cover exactly the 18 stream cars")
    if any(window.circuit != circuit for window in opportunities):
        raise ValueError("Every V92 opportunity must belong to the selected circuit")
    if not allow_unvalidated_windows:
        unvalidated = [window.window_id for window in opportunities
                       if window.calibration_status.strip().upper() != EMPIRICALLY_VALIDATED_WINDOW_STATUS]
        if unvalidated:
            raise ValueError(
                "V164 refuses unvalidated passing windows; empirical validation required: "
                + ", ".join(unvalidated)
            )

    geometry_by_id = {window.window_id: window for window in duel_windows}
    if len(geometry_by_id) != len(duel_windows) or any(not key for key in geometry_by_id):
        raise ValueError("V155 geometry window IDs must be unique and non-empty")

    samples = to_v92_samples_v157(stream)
    race_laps = max(sample.lap for sample in samples)
    crossings = detect_window_crossings_v92(
        circuit, samples, opportunities, race_laps=race_laps,
        max_sample_gap_s=max_sample_gap_s,
        max_lateral_error_m=max_lateral_error_m,
        minimum_speed_kmh=minimum_speed_kmh,
    )

    resolved: list[GeometricDuelResultV155] = []
    for crossing in crossings:
        geometry = geometry_by_id.get(crossing.window_id)
        if geometry is None:
            raise ValueError(
                f"V92 opportunity {crossing.window_id} has no matching V155 geometry"
            )
        pair_ids = {crossing.attacker_car_id, crossing.defender_car_id}
        pair_samples = tuple(
            sample for sample in samples
            if sample.lap == crossing.lap and sample.car_id in pair_ids
        )
        pair_context = {car_id: driver_context[car_id] for car_id in pair_ids}
        pair_results = resolve_geometric_duels_v155(
            circuit, pair_samples, [geometry], pair_context,
            race_laps=crossing.lap, max_sample_gap_s=max_sample_gap_s,
            max_lateral_error_m=max_lateral_error_m,
            minimum_speed_kmh=minimum_speed_kmh,
            source=stream.provenance,
        )
        for duel in pair_results:
            if (duel.attacker_car_id != crossing.attacker_car_id
                    or duel.defender_car_id != crossing.defender_car_id):
                raise ValueError("V155 geometric order conflicts with the exact V92 pair")
            resolved.append(duel)

    return RuntimeDuelResultV164(
        circuit, stream.provenance, len(stream.ticks), len(samples),
        tuple(crossings), tuple(resolved),
    )


__all__ = ["RuntimeDuelResultV164", "resolve_runtime_duels_v164"]
