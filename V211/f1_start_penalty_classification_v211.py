"""V211 — apply approved V210 false-start penalties before frozen V95 points.

This is an additive classification adapter. It does not change V91 race
physics or V95's 10/6/4/3/2/1 points/tie-sharing rules. Lap-by-lap standings
remain the unpenalized historical race trace; only final elapsed times are
adjusted before the official final classification is recomputed.
"""
from __future__ import annotations

from dataclasses import dataclass, replace
from math import isfinite

from f1_integrated_race_v93 import IntegratedRaceV93
from f1_race_classification_v95 import ClassifiedRaceV95, classify_race_v95
from f1_start_procedure_v210 import FALSE_START_PENALTY_S, StartProcedureResultV210


@dataclass(frozen=True)
class AppliedStartPenaltyV211:
    car_id: str
    reason: str
    seconds: float


@dataclass(frozen=True)
class StartPenaltyClassificationV211:
    classified_race: ClassifiedRaceV95
    applied_penalties: tuple[AppliedStartPenaltyV211, ...]
    pre_penalty_order: tuple[str, ...]
    final_order: tuple[str, ...]
    classification_status: str


def apply_start_penalties_and_classify_v211(
    integrated_race: IntegratedRaceV93,
    start_result: StartProcedureResultV210,
) -> StartPenaltyClassificationV211:
    """Apply V210 false-start seconds to V93 final times, then classify via V95."""
    standings = tuple(integrated_race.result.final_standings)
    if len(standings) != 18:
        raise ValueError("V211 requires exactly 18 final race standings")
    car_ids = tuple(row.car_id for row in standings)
    if len(set(car_ids)) != 18:
        raise ValueError("V211 requires 18 unique final-standing car IDs")

    assessments = tuple(start_result.car_assessments)
    assessment_ids = tuple(row.car_id for row in assessments)
    if len(assessments) != 18 or len(set(assessment_ids)) != 18 or set(assessment_ids) != set(car_ids):
        raise ValueError("V211 start assessments must cover the exact 18 classified cars")

    penalty_by_car: dict[str, float] = {}
    audit: list[AppliedStartPenaltyV211] = []
    for assessment in assessments:
        if assessment.false_start is True:
            if assessment.penalty_seconds != FALSE_START_PENALTY_S:
                raise ValueError("V211 false-start penalty must equal the approved 5 seconds")
            penalty = float(FALSE_START_PENALTY_S)
            audit.append(AppliedStartPenaltyV211(
                assessment.car_id, "FALSE_START_BEFORE_LIGHTS_OUT", penalty
            ))
        else:
            if assessment.penalty_seconds != 0:
                raise ValueError("V211 only applies the approved penalty to a detected false start")
            penalty = 0.0
        penalty_by_car[assessment.car_id] = penalty

    pre_order = tuple(row.car_id for row in sorted(standings, key=lambda row: (row.elapsed_s, row.position)))
    adjusted = []
    for row in standings:
        if isinstance(row.elapsed_s, bool) or not isinstance(row.elapsed_s, (int, float)) or not isfinite(row.elapsed_s):
            raise ValueError("V211 final elapsed times must be finite numbers")
        adjusted.append(replace(row, elapsed_s=round(float(row.elapsed_s) + penalty_by_car[row.car_id], 3)))

    ordered = sorted(adjusted, key=lambda row: (row.elapsed_s, row.position))
    leader_time = ordered[0].elapsed_s
    final_rows = tuple(
        replace(row, position=index, gap_to_leader_s=round(row.elapsed_s - leader_time, 3))
        for index, row in enumerate(ordered, start=1)
    )
    updated_result = replace(
        integrated_race.result,
        final_standings=final_rows,
        note=(integrated_race.result.note.rstrip()
              + " V211: approved V210 false-start penalties applied to final elapsed times before V95 classification."),
    )
    updated_race = replace(integrated_race, result=updated_result)
    classified = classify_race_v95(updated_race)

    return StartPenaltyClassificationV211(
        classified_race=classified,
        applied_penalties=tuple(audit),
        pre_penalty_order=pre_order,
        final_order=tuple(row.car_id for row in final_rows),
        classification_status="V210_FALSE_START_PENALTIES_APPLIED_BEFORE_V95",
    )


__all__ = [
    "AppliedStartPenaltyV211",
    "StartPenaltyClassificationV211",
    "apply_start_penalties_and_classify_v211",
]
