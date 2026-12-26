"""V207 — evidence-only recorder for the qualitative race-start contract.

The project continuity confirms five starting lights, a variable lights-out
delay, player reaction, false start on anticipation and a late-launch concept.
No validated numeric reaction threshold, delay range, penalty or launch bonus
has been recovered. V207 therefore records supplied timestamps and flags only
movement that is strictly earlier than lights out. It does not classify a
positive reaction as late/good and does not apply penalties.
"""
from __future__ import annotations

from dataclasses import dataclass
from math import isfinite
from typing import Mapping, Sequence

from f1_starting_grid_v187 import StartingGridV187


FORMATION_LAP_STATUSES_V207 = ("COMPLETED", "NOT_COMPLETED", "NOT_RECORDED")


@dataclass(frozen=True)
class CarStartEvidenceV207:
    car_id: str
    movement_timestamp_s: float | None
    movement_offset_from_lights_out_s: float | None
    reaction_time_s: float | None
    false_start: bool | None
    assessment: str


@dataclass(frozen=True)
class StartProcedureEvidenceV207:
    grid: StartingGridV187
    formation_lap_status: str
    lights_on_timestamps_s: tuple[float, ...]
    lights_out_timestamp_s: float
    variable_lights_out_delay_s: float
    player_car_id: str
    cars: tuple[CarStartEvidenceV207, ...]
    false_start_car_ids: tuple[str, ...]
    penalties_applied: tuple[str, ...]
    launch_quality_status: str
    provenance: str


def record_start_procedure_v207(
    grid: StartingGridV187,
    expected_car_ids: Sequence[str],
    *,
    formation_lap_status: str,
    lights_on_timestamps_s: Sequence[float],
    lights_out_timestamp_s: float,
    movement_timestamps_s: Mapping[str, float | None],
    player_car_id: str,
) -> StartProcedureEvidenceV207:
    """Record externally observed start events without inventing thresholds."""
    grid.validate(expected_car_ids)
    car_ids = {slot.car_id for slot in grid.slots}
    if formation_lap_status not in FORMATION_LAP_STATUSES_V207:
        raise ValueError("V207 formation-lap status is not recognized")
    if player_car_id not in car_ids:
        raise ValueError("V207 player car must belong to the validated 18-car grid")
    lights = tuple(float(value) for value in lights_on_timestamps_s)
    if len(lights) != 5:
        raise ValueError("V207 requires exactly five starting-light timestamps")
    if not all(isfinite(value) for value in lights):
        raise ValueError("V207 starting-light timestamps must be finite")
    if any(right <= left for left, right in zip(lights, lights[1:])):
        raise ValueError("V207 starting lights must be recorded in strictly increasing order")
    if not isfinite(lights_out_timestamp_s) or lights_out_timestamp_s <= lights[-1]:
        raise ValueError("V207 lights-out must occur after the fifth light")
    if set(movement_timestamps_s) != car_ids:
        raise ValueError("V207 movement evidence must cover the exact 18 grid car IDs")

    delay = float(lights_out_timestamp_s) - lights[-1]
    cars = []
    false_starts = []
    for slot in sorted(grid.slots, key=lambda item: item.position):
        movement = movement_timestamps_s[slot.car_id]
        if movement is None:
            cars.append(CarStartEvidenceV207(
                slot.car_id, None, None, None, None, "NO_MOVEMENT_SAMPLE"
            ))
            continue
        movement = float(movement)
        if not isfinite(movement):
            raise ValueError("V207 movement timestamps must be finite or None")
        offset = movement - float(lights_out_timestamp_s)
        if offset < 0:
            false_starts.append(slot.car_id)
            cars.append(CarStartEvidenceV207(
                slot.car_id, movement, offset, None, True, "ANTICIPATION_RECORDED"
            ))
        else:
            cars.append(CarStartEvidenceV207(
                slot.car_id, movement, offset, offset, False,
                "REACTION_RECORDED_NOT_CLASSIFIED",
            ))

    return StartProcedureEvidenceV207(
        grid=grid,
        formation_lap_status=formation_lap_status,
        lights_on_timestamps_s=lights,
        lights_out_timestamp_s=float(lights_out_timestamp_s),
        variable_lights_out_delay_s=delay,
        player_car_id=player_car_id,
        cars=tuple(cars),
        false_start_car_ids=tuple(false_starts),
        penalties_applied=(),
        launch_quality_status="NOT_CLASSIFIED_NO_VALIDATED_REACTION_THRESHOLD",
        provenance="EXTERNAL_EVENT_TIMESTAMPS_NO_SYNTHETIC_TIMING",
    )


__all__ = [
    "FORMATION_LAP_STATUSES_V207",
    "CarStartEvidenceV207",
    "StartProcedureEvidenceV207",
    "record_start_procedure_v207",
]
