"""V238 — deterministic, geometry-aware seasonal setup optimum registry.

All eight setup controls use an abstract 0..100 game-points scale. These are
design targets derived from simplified circuit geometry, not physical units
or measured telemetry. Each season after the seed changes every control by an
exact deterministic 2..8 points while retaining immutable prior snapshots.
"""
from __future__ import annotations

import hashlib
from typing import Any

from V114.f1_new_game_setup_v114 import OFFICIAL_GPS
from V115.f1_simplified_circuit_geometry_v115 import load_simplified_circuit_geometry_v115

VERSION = "V238"
SEED_SEASON = 2027
MIN_VALUE = 0
MAX_VALUE = 100
MIN_ANNUAL_CHANGE = 2
MAX_ANNUAL_CHANGE = 8
UNIT = "setup_points_0_100"
SOURCE = "V238_USER_AUTHORIZED_GEOMETRY_DERIVED_GAME_DESIGN"
SOURCE_DATE = "2026-12-26"
PARAMETER_ORDER = (
    "front_wing", "rear_wing", "ride_height", "engine_race_mode",
    "engine_qualifying_mode", "suspension", "brake_balance", "differential",
)


def _clamp(value: int) -> int:
    return max(MIN_VALUE, min(MAX_VALUE, int(value)))


def _base_values(geometry: dict[str, Any]) -> dict[str, int]:
    straight = float(geometry["straight_pct"])
    fast = float(geometry["fast_corner_pct"])
    medium = float(geometry["medium_corner_pct"])
    slow = float(geometry["slow_corner_pct"])
    corner_load = fast * 0.55 + medium * 0.30 + slow * 0.15

    front = _clamp(round(22 + corner_load * 0.75))
    rear = _clamp(front + round(3 + slow * 0.12))
    race_mode = _clamp(round(30 + straight * 0.65 + slow * 0.08))
    return {
        "front_wing": front,
        "rear_wing": rear,
        "ride_height": _clamp(round(62 - straight * 0.28 + slow * 0.12)),
        "engine_race_mode": race_mode,
        "engine_qualifying_mode": _clamp(race_mode + 7),
        "suspension": _clamp(round(32 + fast * 0.70 + medium * 0.35 - slow * 0.10)),
        "brake_balance": _clamp(round(53 + slow * 0.12 - straight * 0.025)),
        "differential": _clamp(round(38 + slow * 0.65 + medium * 0.18)),
    }


def _target_row(gp: str, parameter: str, value: int, annual_delta: int | None) -> dict[str, Any]:
    return {
        "gp": gp,
        "session": "ALL_SESSIONS",
        "parameter": parameter,
        "optimal_value": value,
        "unit": UNIT,
        "status": "APPROVED",
        "source": SOURCE,
        "source_date": SOURCE_DATE,
        "annual_delta_points": annual_delta,
    }


def _validate_snapshot(snapshot: dict[str, Any]) -> None:
    if not isinstance(snapshot, dict) or not isinstance(snapshot.get("season"), int):
        raise ValueError("V238 snapshot requires an integer season")
    circuits = snapshot.get("circuits")
    if not isinstance(circuits, list) or len(circuits) != 18:
        raise ValueError("V238 snapshot must contain exactly 18 circuits")
    if tuple(row.get("gp") for row in circuits) != OFFICIAL_GPS:
        raise ValueError("V238 snapshot must preserve the official 18-GP calendar order")
    for circuit in circuits:
        targets = circuit.get("targets")
        if not isinstance(targets, list) or tuple(row.get("parameter") for row in targets) != PARAMETER_ORDER:
            raise ValueError(f"V238 target list is incomplete or unordered for {circuit.get('gp')!r}")
        for row in targets:
            value = row.get("optimal_value")
            if isinstance(value, bool) or not isinstance(value, int) or not MIN_VALUE <= value <= MAX_VALUE:
                raise ValueError("V238 optimum must be an integer in the 0..100 game-points scale")
            if row.get("status") != "APPROVED" or row.get("unit") != UNIT:
                raise ValueError("V238 target approval or unit is invalid")


def build_initial_season_v238(season: int = SEED_SEASON) -> dict[str, Any]:
    """Build the geometry-derived seed season; later seasons must use the prior snapshot."""
    if isinstance(season, bool) or not isinstance(season, int) or season != SEED_SEASON:
        raise ValueError(f"V238 initial snapshot is fixed to season {SEED_SEASON}")
    geometries = {row["gp"]: row for row in load_simplified_circuit_geometry_v115()}
    circuits = []
    for gp in OFFICIAL_GPS:
        values = _base_values(geometries[gp])
        circuits.append({
            "gp": gp,
            "venue": geometries[gp]["venue"],
            "geometry_status": "SIMPLIFIED_GEOMETRY_ONLY",
            "targets": [_target_row(gp, key, values[key], None) for key in PARAMETER_ORDER],
        })
    snapshot = {
        "version": VERSION,
        "season": season,
        "unit": UNIT,
        "annual_change_rule": "each of 8 parameters per GP changes by 2..8 points from previous season",
        "circuits": circuits,
        "previous_season_preserved": True,
        "provenance": SOURCE,
        "source_date": SOURCE_DATE,
    }
    _validate_snapshot(snapshot)
    return snapshot


def _annual_step(previous_value: int, season: int, gp: str, parameter: str) -> tuple[int, int]:
    seed = f"{VERSION}|{season}|{gp}|{parameter}".encode("utf-8")
    digest = hashlib.sha256(seed).digest()
    magnitude = MIN_ANNUAL_CHANGE + digest[0] % (MAX_ANNUAL_CHANGE - MIN_ANNUAL_CHANGE + 1)
    direction = 1 if digest[1] % 2 else -1
    candidate = previous_value + direction * magnitude
    if not MIN_VALUE <= candidate <= MAX_VALUE:
        candidate = previous_value - direction * magnitude
    if not MIN_VALUE <= candidate <= MAX_VALUE:
        raise ValueError("V238 cannot apply annual change inside the 0..100 scale")
    return candidate, candidate - previous_value


def build_next_season_v238(previous_snapshot: dict[str, Any], season: int) -> dict[str, Any]:
    """Create a new immutable annual snapshot from exactly the preceding season."""
    _validate_snapshot(previous_snapshot)
    previous_season = previous_snapshot["season"]
    if isinstance(season, bool) or not isinstance(season, int) or season != previous_season + 1:
        raise ValueError("V238 seasons must be generated consecutively from the prior snapshot")
    circuits = []
    for previous_circuit in previous_snapshot["circuits"]:
        gp = previous_circuit["gp"]
        previous_targets = {row["parameter"]: row for row in previous_circuit["targets"]}
        targets = []
        for parameter in PARAMETER_ORDER:
            old_value = previous_targets[parameter]["optimal_value"]
            value, delta = _annual_step(old_value, season, gp, parameter)
            targets.append(_target_row(gp, parameter, value, delta))
        circuits.append({
            "gp": gp,
            "venue": previous_circuit["venue"],
            "geometry_status": previous_circuit["geometry_status"],
            "targets": targets,
        })
    snapshot = {
        "version": VERSION,
        "season": season,
        "unit": UNIT,
        "annual_change_rule": "each of 8 parameters per GP changes by 2..8 points from previous season",
        "circuits": circuits,
        "previous_season": previous_season,
        "previous_season_preserved": True,
        "provenance": SOURCE,
        "source_date": SOURCE_DATE,
    }
    _validate_snapshot(snapshot)
    return snapshot


def build_season_history_v238(first_season: int, last_season: int) -> tuple[dict[str, Any], ...]:
    if any(isinstance(value, bool) or not isinstance(value, int) for value in (first_season, last_season)):
        raise ValueError("V238 season bounds must be integers")
    if first_season != SEED_SEASON or last_season < first_season:
        raise ValueError(f"V238 history must start at {SEED_SEASON} and end no earlier")
    history = [build_initial_season_v238()]
    for season in range(first_season + 1, last_season + 1):
        history.append(build_next_season_v238(history[-1], season))
    return tuple(history)


__all__ = [
    "VERSION", "SEED_SEASON", "UNIT", "PARAMETER_ORDER",
    "build_initial_season_v238", "build_next_season_v238",
    "build_season_history_v238",
]
