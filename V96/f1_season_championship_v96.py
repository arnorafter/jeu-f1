"""V96 — season championship aggregation from official V95 Grand Prix results.

No sporting tie-break is invented: equal points share the same championship
rank. The module only accumulates points already awarded by V95.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Iterable

from f1_race_classification_v95 import ClassifiedRaceV95


@dataclass(frozen=True)
class ChampionshipEntryV96:
    rank: int
    driver: str
    team: str
    points: float
    race_starts: int


@dataclass(frozen=True)
class TeamChampionshipEntryV96:
    rank: int
    team: str
    points: float
    race_starts: int


@dataclass(frozen=True)
class SeasonChampionshipV96:
    grand_prix: tuple[str, ...]
    drivers: tuple[ChampionshipEntryV96, ...]
    teams: tuple[TeamChampionshipEntryV96, ...]
    completed_grands_prix: int


def _shared_ranks(rows, points_getter):
    ordered = sorted(rows, key=lambda row: (-points_getter(row), row[0]))
    result = []
    previous_points = None
    previous_rank = 0
    for index, row in enumerate(ordered, 1):
        points = points_getter(row)
        rank = previous_rank if points == previous_points else index
        result.append((rank, row))
        previous_points, previous_rank = points, rank
    return result


def build_season_championship_v96(
    races: Iterable[tuple[str, ClassifiedRaceV95]],
) -> SeasonChampionshipV96:
    """Aggregate unique GP classifications; ties share rank without tie-breaks."""
    races = tuple(races)
    if not races:
        raise ValueError("V96 requires at least one classified Grand Prix")

    gp_names = tuple(name for name, _ in races)
    if any(not isinstance(name, str) or not name.strip() for name in gp_names):
        raise ValueError("V96 Grand Prix names must be non-empty")
    if len(set(gp_names)) != len(gp_names):
        raise ValueError("V96 duplicate Grand Prix supplied")

    drivers: dict[str, dict] = {}
    teams: dict[str, dict] = {}
    for gp, classified in races:
        rows = tuple(classified.classification)
        if len(rows) != 18 or len({row.car_id for row in rows}) != 18:
            raise ValueError(f"V96 {gp}: expected 18 unique classified cars")
        if sorted(row.position for row in rows) != list(range(1, 19)):
            raise ValueError(f"V96 {gp}: incomplete race classification")
        seen_drivers = set()
        seen_teams = set()
        for row in rows:
            if not row.driver or not row.team:
                raise ValueError(f"V96 {gp}: missing driver or team identity")
            if row.driver in seen_drivers:
                raise ValueError(f"V96 {gp}: duplicate driver {row.driver}")
            seen_drivers.add(row.driver)
            item = drivers.setdefault(row.driver, {"team": row.team, "points": 0.0, "starts": 0})
            if item["team"] != row.team:
                raise ValueError(f"V96 driver {row.driver} appears for multiple teams")
            item["points"] += float(row.points)
            item["starts"] += 1
            seen_teams.add(row.team)
        for team in seen_teams:
            item = teams.setdefault(team, {"points": 0.0, "starts": 0})
            item["points"] += sum(float(row.points) for row in rows if row.team == team)
            item["starts"] += sum(1 for row in rows if row.team == team)

    driver_rows = [(name, data) for name, data in drivers.items()]
    team_rows = [(name, data) for name, data in teams.items()]
    driver_ranked = _shared_ranks(driver_rows, lambda item: item[1]["points"])
    team_ranked = _shared_ranks(team_rows, lambda item: item[1]["points"])
    driver_entries = tuple(
        ChampionshipEntryV96(rank, name, data["team"], data["points"], data["starts"])
        for rank, (name, data) in driver_ranked
    )
    team_entries = tuple(
        TeamChampionshipEntryV96(rank, name, data["points"], data["starts"])
        for rank, (name, data) in team_ranked
    )
    return SeasonChampionshipV96(gp_names, driver_entries, team_entries, len(gp_names))


__all__ = [
    "ChampionshipEntryV96", "TeamChampionshipEntryV96",
    "SeasonChampionshipV96", "build_season_championship_v96",
]
