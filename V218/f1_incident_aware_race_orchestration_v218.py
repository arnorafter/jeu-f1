"""V218 — complete formation/race orchestration with an incident evidence register.

V218 composes V216 and V217. The incident register is attached to the exact
start procedure produced by the race orchestration, but it does not alter race
physics, penalties, classification, or championship points.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Sequence

from f1_integrated_race_engine_v91 import RaceCarV91, RaceConfigV91
from f1_time_step_motion_engine_v161 import MotionRunV161
from f1_starting_grid_v187 import StartingGridV187
from f1_start_incident_evidence_v217 import (
    StartIncidentObservationV217,
    StartIncidentRegisterV217,
    record_start_incidents_v217,
)
from f1_formation_race_orchestration_v216 import (
    FormationRaceResultV216,
    run_formation_then_race_v216,
)


@dataclass(frozen=True)
class IncidentAwareRaceResultV218:
    race: FormationRaceResultV216
    start_incidents: StartIncidentRegisterV217
    integration_status: str


def run_formation_race_with_incidents_v218(
    cars: Sequence[RaceCarV91],
    race_config: RaceConfigV91,
    gp: str,
    grid: StartingGridV187,
    expected_car_ids: Sequence[str],
    motion_run: MotionRunV161,
    *,
    track_length_m: float,
    grid_gaps_m: Sequence[float],
    max_duration_s: float,
    player_car_id: str,
    seed: int,
    movement_timestamps_s: dict[str, float | None],
    incident_observations: Sequence[StartIncidentObservationV217] = (),
) -> IncidentAwareRaceResultV218:
    """Run V216 end-to-end, then attach source-provided incident evidence."""
    race = run_formation_then_race_v216(
        cars,
        race_config,
        gp,
        grid,
        expected_car_ids,
        motion_run,
        track_length_m=track_length_m,
        grid_gaps_m=grid_gaps_m,
        max_duration_s=max_duration_s,
        player_car_id=player_car_id,
        seed=seed,
        movement_timestamps_s=movement_timestamps_s,
    )
    incidents = record_start_incidents_v217(
        grid,
        expected_car_ids,
        race.formation_start.start_procedure,
        incident_observations,
    )
    return IncidentAwareRaceResultV218(
        race=race,
        start_incidents=incidents,
        integration_status="V91_V216_FORMATION_RACE_WITH_V217_INCIDENT_EVIDENCE",
    )


__all__ = [
    "IncidentAwareRaceResultV218",
    "run_formation_race_with_incidents_v218",
]
