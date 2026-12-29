"""V114 — authoritative new-game roster loading and fail-closed preflight."""
from __future__ import annotations

import csv
import json
import re
import zipfile
from pathlib import Path
from typing import Any

from V115.f1_simplified_circuit_geometry_v115 import load_simplified_circuit_geometry_v115

ROOT = Path(__file__).resolve().parents[1]
ROSTER_ARCHIVE = ROOT / "F1_Race_Physics_V57_research_package.zip"
OFFICIAL_TEAMS = ("Ferrari", "McLaren", "Mercedes", "Benetton", "Williams", "Red Bull")
DRIVER_ATTRIBUTES = ("setup", "overtaking", "defense", "qualifying", "risk", "tyre_management", "fast_corner", "slow_corner", "tactics", "pressure", "dry", "wet")
OFFICIAL_GPS = (
    "Abu Dhabi", "Mexico", "Canada", "Brazil", "Australia", "Silverstone",
    "Monza", "Imola", "Espagne", "Autriche", "Hockenheim", "Nürburgring",
    "Zandvoort", "Japon", "Belgique", "Bahreïn", "États-Unis", "Chine",
)


def _key(value: str) -> str:
    return re.sub(r"[^a-z0-9]", "", value.casefold())


def _column(fieldnames: list[str], candidates: tuple[str, ...]) -> str:
    normalized = {_key(name): name for name in fieldnames if name}
    for candidate in candidates:
        if _key(candidate) in normalized:
            return normalized[_key(candidate)]
    raise ValueError(
        "Official V53 roster is missing a required identity column; "
        f"available columns: {', '.join(fieldnames)}"
    )


def load_official_roster_v114() -> tuple[dict[str, str], ...]:
    """Read the exact committed V53 CSV from the historical source archive."""
    if not ROSTER_ARCHIVE.is_file():
        raise FileNotFoundError("Committed historical driver roster archive is missing")
    with zipfile.ZipFile(ROSTER_ARCHIVE) as archive:
        bad_member = archive.testzip()
        if bad_member:
            raise ValueError(f"Historical roster archive is corrupt: {bad_member}")
        matches = [
            name for name in archive.namelist()
            if Path(name).name == "V53_official_driver_roster.csv"
        ]
        if len(matches) != 1:
            raise ValueError(
                "Expected exactly one V53_official_driver_roster.csv in source archive"
            )
        with archive.open(matches[0]) as raw:
            import io
            text = io.TextIOWrapper(raw, encoding="utf-8-sig", newline="")
            reader = csv.DictReader(text)
            if not reader.fieldnames:
                raise ValueError("Official V53 roster has no CSV header")
            driver_col = _column(
                reader.fieldnames,
                ("driver", "driver_name", "pilot", "pilot_name", "name", "nom"),
            )
            team_col = _column(
                reader.fieldnames,
                ("team", "team_name", "constructor", "constructor_name", "ecurie", "écurie"),
            )
            rows = []
            for row in reader:
                driver = (row.get(driver_col) or "").strip()
                team = (row.get(team_col) or "").strip()
                if not driver or not team:
                    raise ValueError("Official V53 roster contains an empty driver/team identity")
                profile = {"driver": driver, "team": team}
                for attribute in DRIVER_ATTRIBUTES:
                    if attribute not in row:
                        raise ValueError(f"Official V53 roster is missing driver attribute: {attribute}")
                    try:
                        score = int(row[attribute])
                    except (TypeError, ValueError):
                        raise ValueError(f"Official V53 driver attribute {attribute} is not an integer") from None
                    if not 60 <= score <= 100:
                        raise ValueError(f"Official V53 driver attribute {attribute} is outside 60..100")
                    profile[attribute] = score
                rows.append(profile)

    if len(rows) != 18:
        raise ValueError(f"Official V53 roster must contain 18 drivers, found {len(rows)}")
    if len({row["driver"] for row in rows}) != 18:
        raise ValueError("Official V53 roster contains duplicate driver names")
    counts = {team: sum(row["team"] == team for row in rows) for team in OFFICIAL_TEAMS}
    if set(row["team"] for row in rows) != set(OFFICIAL_TEAMS):
        raise ValueError("Official V53 roster does not match the six validated teams")
    if any(count != 3 for count in counts.values()):
        raise ValueError("Official V53 roster must contain exactly three drivers per team")
    return tuple(rows)


def validate_new_game_draft_v114(payload: Any) -> dict[str, Any]:
    """Validate the player's saved setup without inventing any race inputs."""
    if not isinstance(payload, dict) or payload.get("schema_version") != 1:
        raise ValueError("Unsupported new-game draft schema")
    name = payload.get("seasonName")
    team = payload.get("team")
    rounds = payload.get("rounds")
    if not isinstance(name, str) or not name.strip() or len(name.strip()) > 60:
        raise ValueError("Season name must contain 1 to 60 characters")
    if team not in OFFICIAL_TEAMS:
        raise ValueError("Selected team is not one of the six validated teams")
    if not isinstance(rounds, list) or len(rounds) != 18:
        raise ValueError("The complete validated 18-GP calendar must be selected")
    if any(type(index) is not int or not 0 <= index < 18 for index in rounds):
        raise ValueError("Calendar contains an invalid Grand Prix index")
    if len(set(rounds)) != 18 or set(rounds) != set(range(18)):
        raise ValueError("The complete 18-GP calendar must be selected exactly once")

    roster = load_official_roster_v114()
    circuit_geometry = load_simplified_circuit_geometry_v115()
    from V330.f1_final_circuit_integration_v330 import load_final_circuit_decisions_v330
    final_circuit_decisions = load_final_circuit_decisions_v330()
    from V116.f1_simplified_engine_inputs_v116 import (
        load_driver_profiles_v116, build_all_simplified_circuit_profiles_v116,
    )
    engine_drivers = load_driver_profiles_v116()
    engine_circuits = build_all_simplified_circuit_profiles_v116()
    return {
        "schema_version": 1,
        "season_name": name.strip(),
        "selected_team": team,
        "grand_prix_order": list(OFFICIAL_GPS),
        "roster": list(roster),
        "roster_count": len(roster),
        "team_count": len(OFFICIAL_TEAMS),
        "circuit_geometry_count": len(circuit_geometry),
        "circuit_geometry_status": "V329_finally_accepted_for_gameplay",
        "final_circuit_decision_version": "V329",
        "final_accepted_circuit_count": len(final_circuit_decisions),
        "engine_driver_profiles_count": len(engine_drivers),
        "engine_circuit_profiles_count": len(engine_circuits),
        "ready_for_simulation": False,
        "missing_engine_inputs": [
            "race distance and lap-count policy for each Grand Prix (not yet defined in the validated game rules)",
            "approved base lap-time and initial fuel data for all 18 cars",
            "explicit dry tyre allocation and pit strategy for each driver",
            "race-specific settings, weather and engine-mode plans",
            "race-specific event and pit plans required by the chosen strategy",
        ],
        "message": (
            "Configuration and official roster validated. The season cannot yet "
            "be simulated because required per-race inputs are not present in the draft."
        ),
    }


__all__ = [
    "OFFICIAL_TEAMS", "OFFICIAL_GPS", "DRIVER_ATTRIBUTES", "load_official_roster_v114",
    "validate_new_game_draft_v114",
]
