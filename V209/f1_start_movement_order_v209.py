"""V209 — factual ordering of the first recorded car movements.

This module adds a comparative observation to V208. It does not infer track
positions, places gained, a good/late launch, or penalties from movement times.
Equal timestamps share the same competition rank; missing samples stay absent.
"""
from __future__ import annotations

from dataclasses import dataclass

from f1_start_event_recorder_v208 import record_start_procedure_v208
from f1_starting_grid_v187 import StartingGridV187


@dataclass(frozen=True)
class CarMovementOrderV209:
    car_id: str
    grid_position: int
    movement_timestamp_s: float | None
    movement_order_rank: int | None
    assessment: str


@dataclass(frozen=True)
class StartMovementReportV209:
    evidence: object
    movement_order: tuple[CarMovementOrderV209, ...]
    launch_quality_status: str
    inferred_positions_gained: bool
    penalties_applied: tuple[str, ...]


def record_start_movement_order_v209(
    grid: StartingGridV187,
    expected_car_ids: tuple[str, ...] | list[str],
    *,
    formation_lap_status: str,
    lights_on_timestamps_s: tuple[float, ...] | list[float],
    lights_out_timestamp_s: float,
    movement_timestamps_s: dict[str, float | None],
    player_car_id: str,
) -> StartMovementReportV209:
    """Record V208 evidence and rank first movement timestamps without inference."""
    evidence = record_start_procedure_v208(
        grid,
        expected_car_ids,
        formation_lap_status=formation_lap_status,
        lights_on_timestamps_s=lights_on_timestamps_s,
        lights_out_timestamp_s=lights_out_timestamp_s,
        movement_timestamps_s=movement_timestamps_s,
        player_car_id=player_car_id,
    )
    grid_positions = {slot.car_id: slot.position for slot in grid.slots}
    observed = sorted(
        (
            (car.movement_timestamp_s, grid_positions[car.car_id], car.car_id)
            for car in evidence.cars
            if car.movement_timestamp_s is not None
        ),
        key=lambda item: (item[0], item[1]),
    )

    ranks: dict[str, int] = {}
    previous_timestamp: float | None = None
    current_rank = 0
    for index, (timestamp, _position, car_id) in enumerate(observed, start=1):
        if previous_timestamp is None or timestamp != previous_timestamp:
            current_rank = index
        ranks[car_id] = current_rank
        previous_timestamp = timestamp

    rows = []
    for slot in sorted(grid.slots, key=lambda item: item.position):
        timestamp = movement_timestamps_s[slot.car_id]
        if timestamp is None:
            rows.append(CarMovementOrderV209(
                slot.car_id, slot.position, None, None, "NO_MOVEMENT_SAMPLE"
            ))
        else:
            rows.append(CarMovementOrderV209(
                slot.car_id,
                slot.position,
                float(timestamp),
                ranks[slot.car_id],
                "MOVEMENT_ORDER_ONLY_NOT_TRACK_POSITION",
            ))

    return StartMovementReportV209(
        evidence=evidence,
        movement_order=tuple(rows),
        launch_quality_status="NOT_CLASSIFIED_NO_VALIDATED_LAUNCH_CRITERION",
        inferred_positions_gained=False,
        penalties_applied=(),
    )


__all__ = [
    "CarMovementOrderV209",
    "StartMovementReportV209",
    "record_start_movement_order_v209",
]
