"""V341 — independent integrity audit for the V332 full-season JSON artifact."""
from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

POINTS = (10.0, 6.0, 4.0, 3.0, 2.0, 1.0)


class SeasonArtifactAuditErrorV341(ValueError):
    """The exported season artifact violates a structural or points invariant."""


def _require(condition: bool, message: str) -> None:
    if not condition:
        raise SeasonArtifactAuditErrorV341(message)


def audit_full_season_artifact_v341(payload: dict[str, Any]) -> dict[str, Any]:
    """Validate all 18 GP, complete grids, points allocation and championship sums."""
    _require(isinstance(payload, dict), "Artifact root must be a JSON object")
    rounds = payload.get("rounds")
    gp_order = payload.get("grand_prix_order")
    _require(isinstance(rounds, list) and len(rounds) == 18,
             "Artifact must contain exactly 18 completed GP rounds")
    _require(isinstance(gp_order, list) and len(gp_order) == 18,
             "Artifact must declare exactly 18 Grand Prix names")
    round_names = [row.get("grand_prix") for row in rounds if isinstance(row, dict)]
    _require(len(round_names) == 18 and round_names == gp_order,
             "Round order must exactly match grand_prix_order")
    _require(len(set(gp_order)) == 18, "Grand Prix names must be unique")
    _require(payload.get("completed_grands_prix") == 18,
             "completed_grands_prix must equal 18")

    driver_points: dict[str, float] = {}
    driver_teams: dict[str, str] = {}
    team_points: dict[str, float] = {}
    team_starts: dict[str, int] = {}
    winner_counts: dict[str, int] = {}
    team_wins: dict[str, int] = {}
    pit_stop_total = 0

    for gp, round_data in zip(gp_order, rounds):
        classification = round_data.get("classification")
        _require(isinstance(classification, list) and len(classification) == 18,
                 f"{gp}: classification must contain 18 drivers")
        positions = [row.get("position") for row in classification]
        _require(sorted(positions) == list(range(1, 19)),
                 f"{gp}: positions must cover 1..18 exactly")
        drivers = [row.get("driver") for row in classification]
        _require(len(set(drivers)) == 18 and all(isinstance(x, str) and x for x in drivers),
                 f"{gp}: driver identities must be unique and non-empty")
        teams = {row.get("team") for row in classification}
        _require(len(teams) == 6 and all(isinstance(x, str) and x for x in teams),
                 f"{gp}: classification must contain six teams")

        for row in classification:
            driver, team = row["driver"], row["team"]
            _require(isinstance(row.get("elapsed_s"), (int, float))
                     and row["elapsed_s"] > 0, f"{gp}/{driver}: invalid elapsed time")
            tied = row.get("tied_positions")
            _require(isinstance(tied, list) and row["position"] in tied and tied,
                     f"{gp}/{driver}: invalid tied_positions")
            expected = sum(POINTS[p - 1] if 1 <= p <= 6 else 0.0 for p in tied) / len(tied)
            _require(abs(float(row.get("points", -999)) - expected) < 1e-8,
                     f"{gp}/{driver}: points do not match frozen V95 allocation")
            driver_points[driver] = driver_points.get(driver, 0.0) + float(row["points"])
            previous_team = driver_teams.setdefault(driver, team)
            _require(previous_team == team, f"{driver}: team changed during the season")
            team_points[team] = team_points.get(team, 0.0) + float(row["points"])
            team_starts[team] = team_starts.get(team, 0) + 1
        winner = min(classification, key=lambda row: row["position"])
        winner_counts[winner["driver"]] = winner_counts.get(winner["driver"], 0) + 1
        team_wins[winner["team"]] = team_wins.get(winner["team"], 0) + 1
        stops = round_data.get("pit_stops")
        _require(type(stops) is int and stops >= 0, f"{gp}: invalid pit-stop count")
        pit_stop_total += stops

    _require(len(driver_points) == 18, "Season must contain exactly 18 unique drivers")
    _require(len(team_points) == 6, "Season must contain exactly six teams")
    _require(all(team_starts[team] == 54 for team in team_points),
             "Each team must have 54 driver starts across 18 GP")

    driver_championship = payload.get("driver_championship")
    team_championship = payload.get("team_championship")
    _require(isinstance(driver_championship, list) and len(driver_championship) == 18,
             "Driver championship must contain 18 entries")
    _require(isinstance(team_championship, list) and len(team_championship) == 6,
             "Team championship must contain six entries")
    for row in driver_championship:
        name = row.get("driver")
        _require(name in driver_points, f"Championship contains unknown driver: {name}")
        _require(row.get("race_starts") == 18, f"{name}: expected 18 race starts")
        _require(abs(float(row.get("points", -999)) - driver_points[name]) < 1e-8,
                 f"{name}: championship points do not match race classifications")
    for row in team_championship:
        name = row.get("team")
        _require(name in team_points, f"Championship contains unknown team: {name}")
        _require(row.get("race_starts") == 54, f"{name}: expected 54 team starts")
        _require(abs(float(row.get("points", -999)) - team_points[name]) < 1e-8,
                 f"{name}: team points do not match race classifications")

    total_race_points = sum(driver_points.values())
    totals = payload.get("points_totals", {})
    _require(abs(float(totals.get("drivers", -999)) - total_race_points) < 1e-8,
             "Driver points total does not reconcile")
    _require(abs(float(totals.get("teams", -999)) - total_race_points) < 1e-8,
             "Team points total does not reconcile")
    metadata = payload.get("simulation_metadata", {})
    _require(metadata.get("race_count") == 18 and metadata.get("driver_count") == 18
             and metadata.get("team_count") == 6,
             "Simulation metadata does not confirm the full 18x18x6 season")

    return {
        "version": "V341",
        "status": "passed",
        "completed_grands_prix": 18,
        "unique_drivers": 18,
        "teams": 6,
        "driver_starts": 324,
        "team_starts": team_starts,
        "total_points": round(total_race_points, 6),
        "pit_stops": pit_stop_total,
        "race_wins_by_driver": winner_counts,
        "race_wins_by_team": team_wins,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Audit V332 full-season JSON output")
    parser.add_argument("--input", required=True, help="V332 season dashboard JSON")
    args = parser.parse_args()
    payload = json.loads(Path(args.input).read_text(encoding="utf-8"))
    report = audit_full_season_artifact_v341(payload)
    print(json.dumps(report, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()


__all__ = ["SeasonArtifactAuditErrorV341", "audit_full_season_artifact_v341"]
