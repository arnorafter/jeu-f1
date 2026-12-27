"""V126 read-only validator for legacy qualifying and Monaco reference workbooks."""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any


DATA_PATH = Path(__file__).resolve().parents[1] / "data" / "f1-legacy-reference-inventory-v126.json"
SCHEMA = "f1-legacy-reference-inventory-v126"


def load_legacy_reference_inventory_v126(path: str | Path = DATA_PATH) -> dict[str, Any]:
    with Path(path).open("r", encoding="utf-8") as handle:
        inventory = json.load(handle)
    validate_legacy_reference_inventory_v126(inventory)
    return inventory


def validate_legacy_reference_inventory_v126(inventory: dict[str, Any]) -> None:
    if inventory.get("schema") != SCHEMA:
        raise ValueError("Unexpected V126 legacy reference schema")

    guards = inventory.get("guardrails", {})
    required_guards = (
        "legacy_qualifying_only",
        "continuous_telemetry_available_for_legacy_gps",
        "monaco_in_approved_18_gp_calendar",
        "monaco_views_are_independent_sources",
        "may_change_game_rules_or_coefficients",
        "may_be_used_as_physics_calibration",
    )
    if any(key not in guards for key in required_guards):
        raise ValueError("V126 guardrail declaration is incomplete")
    if (
        guards["legacy_qualifying_only"] is not True
        or guards["continuous_telemetry_available_for_legacy_gps"] is not False
        or guards["monaco_in_approved_18_gp_calendar"] is not False
        or guards["monaco_views_are_independent_sources"] is not False
        or guards["may_change_game_rules_or_coefficients"] is not False
        or guards["may_be_used_as_physics_calibration"] is not False
    ):
        raise ValueError("V126 read-only source boundary has been weakened")

    legacy = inventory.get("legacy_qualifying", {})
    records = legacy.get("records", [])
    if len(records) != 40:
        raise ValueError(f"Expected 40 historical qualifying records, got {len(records)}")
    expected = {"Hockenheim": (2019, 20), "Nürburgring": (2020, 20)}
    for circuit, (year, count) in expected.items():
        selected = [row for row in records if row.get("Circuit") == circuit]
        if len(selected) != count:
            raise ValueError(f"{circuit}: expected {count} qualifying rows")
        for row in selected:
            if row.get("Année") != year:
                raise ValueError(f"{circuit}: unexpected season in legacy reference")
            if "Segment utilisé" in row:
                raise ValueError(f"{circuit}: legacy session-phase labels are not part of the game inventory")
            lap_time = row.get("Temps s")
            # A classified driver may have no recorded qualifying lap time;
            # preserve null rather than inventing a value.
            if lap_time is not None and (
                not isinstance(lap_time, (int, float)) or lap_time <= 0
            ):
                raise ValueError(f"{circuit}: invalid qualifying lap time")
            if "Jolpica" not in str(row.get("Source", "")):
                raise ValueError(f"{circuit}: source attribution missing")
            if any(key.lower().startswith(("s1", "s2", "s3", "telemetry")) for key in row):
                raise ValueError(f"{circuit}: unsupported telemetry field found")

    monaco = inventory.get("monaco_2024", {})
    if monaco.get("approved_calendar_status") != "outside_18_gp_calendar":
        raise ValueError("Monaco must remain outside the approved 18-GP calendar")
    if monaco.get("source_views_are_independent") is not False:
        raise ValueError("The two Monaco views must not be counted as independent sources")

    ref_a = monaco.get("reference_a", {})
    a_rows = ref_a.get("records", [])
    if len(a_rows) != 36:
        raise ValueError(f"Expected 36 pilot-level Monaco rows in reference A, got {len(a_rows)}")
    if sum(row.get("Seance") == "Q" for row in a_rows) != 20:
        raise ValueError("Monaco reference A qualifying row count mismatch")
    if sum(row.get("Seance") == "R" for row in a_rows) != 16:
        raise ValueError("Monaco reference A race row count mismatch")

    ref_b = monaco.get("reference_b", {})
    expected_counts = {
        "team_qualifying": 10,
        "team_race_pace": 9,
        "pilot_qualifying": 20,
        "pilot_race_pace": 16,
    }
    for key, count in expected_counts.items():
        rows = ref_b.get(key, [])
        if len(rows) != count:
            raise ValueError(f"Monaco reference B {key}: expected {count}, got {len(rows)}")
        if any(row.get("Circuit") != "Monaco" for row in rows):
            raise ValueError(f"Monaco reference B {key}: non-Monaco row found")


def summarize_legacy_reference_inventory_v126(
    inventory: dict[str, Any] | None = None,
) -> dict[str, Any]:
    data = load_legacy_reference_inventory_v126() if inventory is None else inventory
    validate_legacy_reference_inventory_v126(data)
    legacy = data["legacy_qualifying"]["records"]
    monaco = data["monaco_2024"]
    return {
        "hockenheim_2019_qualifying_rows": sum(
            row["Circuit"] == "Hockenheim" for row in legacy
        ),
        "nurburgring_2020_qualifying_rows": sum(
            row["Circuit"] == "Nürburgring" for row in legacy
        ),
        "monaco_2024_pilot_rows_reference_a": len(monaco["reference_a"]["records"]),
        "monaco_2024_reference_b": {
            key: len(monaco["reference_b"][key])
            for key in (
                "team_qualifying", "team_race_pace",
                "pilot_qualifying", "pilot_race_pace",
            )
        },
        "monaco_is_in_18_gp_calendar": False,
        "legacy_data_is_continuous_telemetry": False,
        "production_calibration_authorized": False,
    }


__all__ = [
    "load_legacy_reference_inventory_v126",
    "validate_legacy_reference_inventory_v126",
    "summarize_legacy_reference_inventory_v126",
]
