"""V291 — pass the official V290 qualifying order into the V216 race engine."""
from __future__ import annotations

from dataclasses import dataclass, replace
from typing import Any, Iterable

from V187.f1_starting_grid_v187 import StartingGridSlotV187, StartingGridV187

VERSION = "V291"


@dataclass(frozen=True)
class QualifyingRaceBridgeResultV291:
    qualifying_result: dict[str, Any]
    starting_grid: StartingGridV187
    starting_order: tuple[str, ...]
    race_result: Any


def run_qualifying_grid_into_race_v291(
    qualifying_result: dict[str, Any],
    cars: Iterable[Any],
    race_config: Any,
    gp: str,
    motion_run: Any,
    *,
    track_length_m: float,
    grid_gaps_m: Iterable[float],
    max_duration_s: float,
    player_car_id: str,
    seed: int,
    movement_timestamps_s: dict[str, float | None],
) -> QualifyingRaceBridgeResultV291:
    """Convert V290's ordered 18-driver result into V187 and invoke V216.

    Cars, physical configuration, motion telemetry and start timestamps remain
    explicit caller inputs. This adapter does not invent V161 dynamics or race
    parameters. V216 receives the qualifying order as both its official grid
    and expected_car_ids / RaceConfigV91.starting_order.
    """
    if not isinstance(qualifying_result, dict) or qualifying_result.get("version") != "V290":
        raise ValueError("V291 requires a validated V290 qualifying result")
    if qualifying_result.get("tie_policy") != "earliest_completed_equal_lap_first":
        raise ValueError("V291 requires the approved chronological qualifying tie-break")

    rows = qualifying_result.get("grid")
    if not isinstance(rows, list) or len(rows) != 18:
        raise ValueError("V291 requires exactly 18 qualifying grid rows")
    positions = [row.get("position") if isinstance(row, dict) else None for row in rows]
    if positions != list(range(1, 19)):
        raise ValueError("V291 qualifying positions must be contiguous from 1 to 18")
    ordered_ids = tuple(row["driver"] for row in rows)
    if any(not isinstance(car_id, str) or not car_id.strip() for car_id in ordered_ids):
        raise ValueError("V291 qualifying grid requires 18 non-empty car IDs")
    if len(set(ordered_ids)) != 18:
        raise ValueError("V291 qualifying grid contains duplicate car IDs")
    if any(row.get("source_session") != ("Q2" if row["position"] <= 9 else "Q1") for row in rows):
        raise ValueError("V291 grid source must be Q2 for positions 1–9 and Q1 for 10–18")

    race_cars = tuple(cars)
    if len(race_cars) != 18 or {getattr(car, "car_id", None) for car in race_cars} != set(ordered_ids):
        raise ValueError("V291 race cars must match the exact 18 qualifying grid IDs")

    slots = tuple(
        StartingGridSlotV187(position, car_id)
        for position, car_id in enumerate(ordered_ids, start=1)
    )
    starting_grid = StartingGridV187(slots)
    ordered_race_config = replace(race_config, starting_order=ordered_ids)

    from V216.f1_formation_race_orchestration_v216 import run_formation_then_race_v216

    race_result = run_formation_then_race_v216(
        cars=race_cars,
        race_config=ordered_race_config,
        gp=gp,
        grid=starting_grid,
        expected_car_ids=ordered_ids,
        motion_run=motion_run,
        track_length_m=track_length_m,
        grid_gaps_m=tuple(grid_gaps_m),
        max_duration_s=max_duration_s,
        player_car_id=player_car_id,
        seed=seed,
        movement_timestamps_s=movement_timestamps_s,
    )
    return QualifyingRaceBridgeResultV291(
        qualifying_result=qualifying_result,
        starting_grid=starting_grid,
        starting_order=ordered_ids,
        race_result=race_result,
    )


__all__ = ["VERSION", "QualifyingRaceBridgeResultV291", "run_qualifying_grid_into_race_v291"]
