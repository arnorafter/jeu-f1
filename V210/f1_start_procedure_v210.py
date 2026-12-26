"""V210 — approved race-start procedure layered over V187–V209.

The formation-lap contract is represented as an ordered one-lap plan; this
module does not claim to integrate lap-distance physics or car trajectories.
Start timing is reproducible from an explicit seed. Reactions are measured
from supplied movement timestamps; no extra driver attribute is introduced.
"""
from __future__ import annotations

from dataclasses import dataclass
import random
from typing import Mapping, Sequence

from f1_start_movement_order_v209 import StartMovementReportV209, record_start_movement_order_v209
from f1_starting_grid_v187 import StartingGridV187


BLUE_PRESTART_DURATION_S = 5.0
RED_LIGHT_INTERVAL_S = 1.0
LIGHTS_OUT_DELAY_MIN_S = 1.0
LIGHTS_OUT_DELAY_MAX_S = 3.0
FALSE_START_PENALTY_S = 5.0


@dataclass(frozen=True)
class FormationLapPlanV210:
    laps: int
    car_order: tuple[str, ...]
    pole_sitter_car_id: str
    overtaking_policy: str
    restore_order_exception: bool
    physical_lap_simulated: bool = False


@dataclass(frozen=True)
class StartSignalV210:
    blue_prestart_timestamp_s: float
    blue_prestart_duration_s: float
    red_light_timestamps_s: tuple[float, ...]
    lights_out_timestamp_s: float
    lights_out_delay_after_fifth_red_s: float
    seed: int


@dataclass(frozen=True)
class CarStartAssessmentV210:
    car_id: str
    reaction_time_s: float | None
    reaction_category: str
    false_start: bool | None
    penalty_seconds: float


@dataclass(frozen=True)
class StartProcedureResultV210:
    formation_lap: FormationLapPlanV210
    signal: StartSignalV210
    movement_report: StartMovementReportV209
    car_assessments: tuple[CarStartAssessmentV210, ...]
    total_false_start_penalty_seconds: float


def build_formation_lap_plan_v210(
    grid: StartingGridV187, expected_car_ids: Sequence[str]
) -> FormationLapPlanV210:
    """Create the approved one-lap grid-order plan without pretending to run physics."""
    grid.validate(expected_car_ids)
    ordered_ids = tuple(slot.car_id for slot in sorted(grid.slots, key=lambda x: x.position))
    return FormationLapPlanV210(
        laps=1,
        car_order=ordered_ids,
        pole_sitter_car_id=ordered_ids[0],
        overtaking_policy="FORBIDDEN_EXCEPT_TO_RESTORE_ORIGINAL_GRID_ORDER_AFTER_DELAY",
        restore_order_exception=True,
        physical_lap_simulated=False,
    )


def build_start_signal_v210(*, seed: int) -> StartSignalV210:
    """Build the blue + five-red + seeded 1–3 s lights-out timeline."""
    if isinstance(seed, bool) or not isinstance(seed, int):
        raise ValueError("V210 seed must be an integer")
    blue_at = 0.0
    first_red_at = blue_at + BLUE_PRESTART_DURATION_S
    red_times = tuple(first_red_at + i * RED_LIGHT_INTERVAL_S for i in range(5))
    delay = random.Random(seed).uniform(LIGHTS_OUT_DELAY_MIN_S, LIGHTS_OUT_DELAY_MAX_S)
    return StartSignalV210(
        blue_prestart_timestamp_s=blue_at,
        blue_prestart_duration_s=BLUE_PRESTART_DURATION_S,
        red_light_timestamps_s=red_times,
        lights_out_timestamp_s=red_times[-1] + delay,
        lights_out_delay_after_fifth_red_s=delay,
        seed=seed,
    )


def classify_reaction_v210(reaction_time_s: float | None) -> str:
    """Classify a non-negative measured reaction using the approved game bands."""
    if reaction_time_s is None:
        return "NO_MOVEMENT_SAMPLE"
    if reaction_time_s < 0:
        return "FALSE_START"
    if reaction_time_s <= 0.20:
        return "EXCEPTIONAL"
    if reaction_time_s <= 0.30:
        return "EXCELLENT"
    if reaction_time_s <= 0.40:
        return "GOOD"
    if reaction_time_s <= 0.50:
        return "AVERAGE"
    if reaction_time_s <= 0.65:
        return "SLOW"
    return "POOR"


def evaluate_start_v210(
    grid: StartingGridV187,
    expected_car_ids: Sequence[str],
    *,
    player_car_id: str,
    seed: int,
    formation_lap_status: str,
    movement_timestamps_s: Mapping[str, float | None],
) -> StartProcedureResultV210:
    """Evaluate an observed start; only anticipation receives the fixed 5 s penalty."""
    if formation_lap_status != "COMPLETED":
        raise ValueError("V210 standing start requires the formation lap to be completed")
    formation = build_formation_lap_plan_v210(grid, expected_car_ids)
    signal = build_start_signal_v210(seed=seed)
    report = record_start_movement_order_v209(
        grid,
        expected_car_ids,
        formation_lap_status=formation_lap_status,
        lights_on_timestamps_s=signal.red_light_timestamps_s,
        lights_out_timestamp_s=signal.lights_out_timestamp_s,
        movement_timestamps_s=dict(movement_timestamps_s),
        player_car_id=player_car_id,
    )
    assessments = []
    for car in report.evidence.cars:
        category = classify_reaction_v210(car.reaction_time_s)
        penalty = FALSE_START_PENALTY_S if car.false_start is True else 0.0
        assessments.append(CarStartAssessmentV210(
            car_id=car.car_id,
            reaction_time_s=car.reaction_time_s,
            reaction_category=category,
            false_start=car.false_start,
            penalty_seconds=penalty,
        ))
    return StartProcedureResultV210(
        formation_lap=formation,
        signal=signal,
        movement_report=report,
        car_assessments=tuple(assessments),
        total_false_start_penalty_seconds=sum(x.penalty_seconds for x in assessments),
    )


__all__ = [
    "BLUE_PRESTART_DURATION_S",
    "RED_LIGHT_INTERVAL_S",
    "LIGHTS_OUT_DELAY_MIN_S",
    "LIGHTS_OUT_DELAY_MAX_S",
    "FALSE_START_PENALTY_S",
    "FormationLapPlanV210",
    "StartSignalV210",
    "CarStartAssessmentV210",
    "StartProcedureResultV210",
    "build_formation_lap_plan_v210",
    "build_start_signal_v210",
    "classify_reaction_v210",
    "evaluate_start_v210",
]
