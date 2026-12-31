"""V342 — strict championship identity and uniqueness audit, additive to V341."""
from __future__ import annotations

from typing import Any
import argparse
import json
from pathlib import Path

from V341.audit_full_season_artifact_v341 import (
    SeasonArtifactAuditErrorV341,
    audit_full_season_artifact_v341,
)


def audit_championship_identity_v342(payload: dict[str, Any]) -> dict[str, Any]:
    """Require championship tables to contain each race identity exactly once."""
    race_drivers = {
        row["driver"]
        for round_data in payload["rounds"]
        for row in round_data["classification"]
    }
    race_teams = {
        row["team"]
        for round_data in payload["rounds"]
        for row in round_data["classification"]
    }
    driver_rows = payload["driver_championship"]
    team_rows = payload["team_championship"]
    driver_names = [row.get("driver") for row in driver_rows]
    team_names = [row.get("team") for row in team_rows]

    if len(driver_names) != len(set(driver_names)):
        raise SeasonArtifactAuditErrorV341("Driver championship identities must be unique")
    if set(driver_names) != race_drivers:
        raise SeasonArtifactAuditErrorV341("Driver championship identities must exactly match race classifications")
    if len(team_names) != len(set(team_names)):
        raise SeasonArtifactAuditErrorV341("Team championship identities must be unique")
    if set(team_names) != race_teams:
        raise SeasonArtifactAuditErrorV341("Team championship identities must exactly match race classifications")

    baseline = audit_full_season_artifact_v341(payload)
    return {**baseline, "championship_identity_check": "passed"}


def main() -> None:
    parser = argparse.ArgumentParser(description="Audit championship identities in a V332 season artifact")
    parser.add_argument("--input", required=True)
    args = parser.parse_args()
    payload = json.loads(Path(args.input).read_text(encoding="utf-8"))
    print(json.dumps(audit_championship_identity_v342(payload), ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
