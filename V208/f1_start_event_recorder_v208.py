"""V208 — strict numeric validation for V207 start-event timestamps.

V208 is a fail-closed input adapter. It preserves V207's evidence semantics
and adds no timing range, reaction threshold, penalty, or launch rule.
"""
from __future__ import annotations

from collections.abc import Mapping, Sequence
from math import isfinite
from numbers import Real

from f1_starting_grid_v187 import StartingGridV187
from f1_start_event_recorder_v207 import (
    StartProcedureEvidenceV207,
    record_start_procedure_v207,
)


def _timestamp(value: object, label: str) -> float:
    if isinstance(value, bool) or not isinstance(value, Real):
        raise ValueError(f"V208 {label} must be a numeric timestamp, not bool or text")
    result = float(value)
    if not isfinite(result):
        raise ValueError(f"V208 {label} must be finite")
    return result


def record_start_procedure_v208(
    grid: StartingGridV187,
    expected_car_ids: Sequence[str],
    *,
    formation_lap_status: str,
    lights_on_timestamps_s: Sequence[float],
    lights_out_timestamp_s: float,
    movement_timestamps_s: Mapping[str, float | None],
    player_car_id: str,
) -> StartProcedureEvidenceV207:
    """Validate timestamp types before delegating to the canonical V207 recorder."""
    if isinstance(lights_on_timestamps_s, (str, bytes)):
        raise ValueError("V208 starting-light timestamps must be a sequence of numbers")
    try:
        raw_lights = tuple(lights_on_timestamps_s)
    except TypeError as exc:
        raise ValueError("V208 starting-light timestamps must be a sequence of numbers") from exc
    if len(raw_lights) != 5:
        raise ValueError("V208 requires exactly five starting-light timestamps")
    lights = tuple(_timestamp(value, "starting-light timestamp") for value in raw_lights)
    lights_out = _timestamp(lights_out_timestamp_s, "lights-out timestamp")

    if not isinstance(movement_timestamps_s, Mapping):
        raise ValueError("V208 movement timestamps must be a car-ID mapping")
    normalized_movements: dict[str, float | None] = {}
    for car_id, value in movement_timestamps_s.items():
        if value is None:
            normalized_movements[car_id] = None
        else:
            normalized_movements[car_id] = _timestamp(value, "movement timestamp")

    return record_start_procedure_v207(
        grid,
        expected_car_ids,
        formation_lap_status=formation_lap_status,
        lights_on_timestamps_s=lights,
        lights_out_timestamp_s=lights_out,
        movement_timestamps_s=normalized_movements,
        player_car_id=player_car_id,
    )


__all__ = ["record_start_procedure_v208"]
