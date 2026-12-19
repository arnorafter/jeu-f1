"""V95 — official race classification and shared-points allocation.

Classification consumes the integrated V93 result without changing race physics.
Exact chronometer ties share equally the points attached to all occupied places,
including a zero-point place immediately outside the six scoring positions.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Tuple

from f1_integrated_race_v93 import IntegratedRaceV93, simulate_integrated_race_v93
from f1_integrated_race_engine_v91 import RaceCarV91, RaceConfigV91

POINTS_BY_POSITION_V95 = (10, 6, 4, 3, 2, 1)


@dataclass(frozen=True)
class DriverRacePointsV95:
    position: int
    car_id: str
    driver: str
    team: str
    elapsed_s: float
    points: float
    tied_positions: Tuple[int, ...]


@dataclass(frozen=True)
class ClassifiedRaceV95:
    race: IntegratedRaceV93
    classification: Tuple[DriverRacePointsV95, ...]
    points_by_team: Tuple[Tuple[str, float], ...]


def _points_for_positions(positions: tuple[int, ...]) -> float:
    total = sum(POINTS_BY_POSITION_V95[p - 1] if 1 <= p <= len(POINTS_BY_POSITION_V95) else 0
                for p in positions)
    return total / len(positions)


def classify_race_v95(race: IntegratedRaceV93) -> ClassifiedRaceV95:
    """Apply the frozen 10/6/4/3/2/1 scale and exact-time tie sharing."""
    rows = tuple(race.result.final_standings)
    if len(rows) != 18:
        raise ValueError("V95 requires exactly 18 final race standings")
    if len({row.car_id for row in rows}) != 18:
        raise ValueError("V95 requires 18 unique car IDs")
    if sorted(row.position for row in rows) != list(range(1, 19)):
        raise ValueError("V95 requires a complete 1..18 race classification")

    groups: dict[float, list] = {}
    for row in rows:
        groups.setdefault(row.elapsed_s, []).append(row)

    points_by_car: dict[str, DriverRacePointsV95] = {}
    for tied_rows in groups.values():
        tied_rows.sort(key=lambda row: row.position)
        positions = tuple(row.position for row in tied_rows)
        shared = _points_for_positions(positions) if len(positions) > 1 else (
            POINTS_BY_POSITION_V95[positions[0] - 1] if positions[0] <= 6 else 0.0
        )
        for row in tied_rows:
            points_by_car[row.car_id] = DriverRacePointsV95(
                row.position, row.car_id, row.driver, row.team,
                row.elapsed_s, float(shared), positions,
            )

    classification = tuple(points_by_car[row.car_id] for row in sorted(rows, key=lambda x: x.position))
    team_totals: dict[str, float] = {}
    for item in classification:
        team_totals[item.team] = team_totals.get(item.team, 0.0) + item.points
    return ClassifiedRaceV95(
        race, classification,
        tuple(sorted(team_totals.items())),
    )


def simulate_classified_race_v95(
    cars: tuple[RaceCarV91, ...] | list[RaceCarV91],
    config: RaceConfigV91,
    gp: str,
) -> ClassifiedRaceV95:
    """Run the V92→V93 race and return the official points classification."""
    return classify_race_v95(simulate_integrated_race_v93(cars, config, gp))


__all__ = [
    "POINTS_BY_POSITION_V95", "DriverRacePointsV95", "ClassifiedRaceV95",
    "classify_race_v95", "simulate_classified_race_v95",
]
