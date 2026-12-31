"""Tests for the independent V341 full-season artifact audit."""
from __future__ import annotations

import unittest

from V341.audit_full_season_artifact_v341 import (
    SeasonArtifactAuditErrorV341,
    audit_full_season_artifact_v341,
)


def _valid_payload():
    gps = [f"GP-{index:02d}" for index in range(18)]
    drivers = [f"Driver-{index:02d}" for index in range(18)]
    teams = [f"Team-{index // 3 + 1}" for index in range(18)]
    points_by_position = (10, 6, 4, 3, 2, 1)
    totals = {driver: 0 for driver in drivers}
    team_totals = {team: 0 for team in set(teams)}
    rounds = []
    for gp in gps:
        classification = []
        for index, (driver, team) in enumerate(zip(drivers, teams), 1):
            points = points_by_position[index - 1] if index <= 6 else 0
            totals[driver] += points
            team_totals[team] += points
            classification.append({
                "position": index, "driver": driver, "team": team,
                "elapsed_s": 5000 + index, "points": points,
                "tied_positions": [index],
            })
        rounds.append({"grand_prix": gp, "classification": classification, "pit_stops": 30})
    return {
        "completed_grands_prix": 18,
        "grand_prix_order": gps,
        "rounds": rounds,
        "driver_championship": [
            {"driver": d, "points": totals[d], "race_starts": 18} for d in drivers
        ],
        "team_championship": [
            {"team": t, "points": team_totals[t], "race_starts": 54} for t in team_totals
        ],
        "points_totals": {
            "drivers": sum(totals.values()), "teams": sum(team_totals.values())
        },
        "simulation_metadata": {"race_count": 18, "driver_count": 18, "team_count": 6},
    }


class TestFullSeasonArtifactAuditV341(unittest.TestCase):
    def test_accepts_complete_reconciled_season(self):
        report = audit_full_season_artifact_v341(_valid_payload())
        self.assertEqual(report["status"], "passed")
        self.assertEqual(report["driver_starts"], 324)
        self.assertEqual(report["teams"], 6)

    def test_rejects_missing_driver_from_a_round(self):
        payload = _valid_payload()
        payload["rounds"][0]["classification"].pop()
        with self.assertRaisesRegex(SeasonArtifactAuditErrorV341, "18 drivers"):
            audit_full_season_artifact_v341(payload)

    def test_rejects_championship_points_mismatch(self):
        payload = _valid_payload()
        payload["driver_championship"][0]["points"] += 1
        with self.assertRaisesRegex(SeasonArtifactAuditErrorV341, "championship points"):
            audit_full_season_artifact_v341(payload)

    def test_rejects_invalid_v95_points(self):
        payload = _valid_payload()
        payload["rounds"][0]["classification"][0]["points"] = 0
        with self.assertRaisesRegex(SeasonArtifactAuditErrorV341, "frozen V95"):
            audit_full_season_artifact_v341(payload)


if __name__ == "__main__":
    unittest.main()
