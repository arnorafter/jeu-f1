"""V244 — bridge approved V248/V249/V250 snapshots into V242.

The six non-engine controls are loaded from the actual committed snapshots.
Engine session targets are deliberately a separate, complete, approved input;
this adapter never invents their values or falls back to ALL_SESSIONS.
"""
from __future__ import annotations

import json
from collections.abc import Iterable, Mapping
from pathlib import Path
from typing import Any

from V114.f1_new_game_setup_v114 import OFFICIAL_GPS
from V237.setup_penalty_engine_v237 import PARAMETER_ORDER
from V242.session_specific_setup_optima_v242 import (
    SHARED_PARAMETERS,
    SESSION_SPECIFIC_PARAMETERS,
    VALID_SESSIONS,
    VALID_WEATHER,
    OptimaResolutionError,
    calculate_setup_penalty_v242,
)

VERSION = "V244"
EXPECTED_SNAPSHOT_VERSIONS = {"DRY": "V248", "WET": "V249", "SOAKED": "V250"}
UNIT = "setup_points_0_100"
ENGINE_CALIBRATION_VERSION = "V251_ENGINE_SESSION_CALIBRATION"
_ENGINE_FIELDS = {"gp", "season", "weather", "session", "parameter", "optimal_value", "status"}


class SnapshotAdapterError(ValueError):
    """Raised when an immutable source snapshot is malformed or inconsistent."""


def load_seed_snapshots_v244(root: str | Path | None = None) -> dict[str, dict[str, Any]]:
    """Read the exact committed dry, wet and soaked JSON snapshots."""
    repository_root = Path(root) if root is not None else Path(__file__).resolve().parents[1]
    paths = {
        "DRY": repository_root / "V248" / "seasonal_optima_2027.json",
        "WET": repository_root / "V249" / "optima_wet_2027.json",
        "SOAKED": repository_root / "V250" / "optima_soaked_2027.json",
    }
    snapshots: dict[str, dict[str, Any]] = {}
    for weather, path in paths.items():
        if not path.is_file():
            raise FileNotFoundError(f"Required approved {weather} snapshot is missing: {path}")
        snapshots[weather] = json.loads(path.read_text(encoding="utf-8"))
    return snapshots


def _validate_snapshot(snapshot: Mapping[str, Any], weather: str, season: int) -> None:
    if not isinstance(snapshot, Mapping):
        raise SnapshotAdapterError(f"{weather} snapshot must be an object")
    if snapshot.get("version") != EXPECTED_SNAPSHOT_VERSIONS[weather]:
        raise SnapshotAdapterError(f"{weather} snapshot must be {EXPECTED_SNAPSHOT_VERSIONS[weather]}")
    if snapshot.get("season") != season:
        raise SnapshotAdapterError(f"{weather} snapshot season does not match requested season")
    if snapshot.get("unit") != UNIT:
        raise SnapshotAdapterError(f"{weather} snapshot uses an unexpected points scale")
    circuits = snapshot.get("circuits")
    if not isinstance(circuits, list) or len(circuits) != len(OFFICIAL_GPS):
        raise SnapshotAdapterError(f"{weather} snapshot must contain all 18 official GPs")
    if tuple(c.get("gp") for c in circuits) != OFFICIAL_GPS:
        raise SnapshotAdapterError(f"{weather} snapshot does not preserve official GP order")
    for circuit in circuits:
        targets = circuit.get("targets")
        if not isinstance(targets, list) or tuple(t.get("parameter") for t in targets) != PARAMETER_ORDER:
            raise SnapshotAdapterError(f"{weather} target list is incomplete or unordered for {circuit.get('gp')}")
        for target in targets:
            value = target.get("optimal_value")
            if target.get("session") != "ALL_SESSIONS":
                raise SnapshotAdapterError("Source snapshots must remain ALL_SESSIONS archives")
            if target.get("status") != "APPROVED" or target.get("unit") != UNIT:
                raise SnapshotAdapterError("Source snapshot contains an unapproved target or invalid unit")
            if isinstance(value, bool) or not isinstance(value, int) or not 0 <= value <= 100:
                raise SnapshotAdapterError("Source snapshot contains an invalid 0..100 target")


def build_shared_target_records_v244(
    snapshots: Mapping[str, Mapping[str, Any]], *, season: int
) -> list[dict[str, Any]]:
    """Flatten the six approved non-engine targets from all three snapshots.

    Returns 18 GPs × 3 weather states × 6 shared controls = 324 records.
    The two legacy ALL_SESSIONS engine rows are intentionally not promoted
    into session-specific targets.
    """
    if set(snapshots) != set(VALID_WEATHER):
        raise SnapshotAdapterError("Exactly DRY, WET and SOAKED snapshots are required")
    records: list[dict[str, Any]] = []
    for weather in ("DRY", "WET", "SOAKED"):
        snapshot = snapshots[weather]
        _validate_snapshot(snapshot, weather, season)
        for circuit in snapshot["circuits"]:
            for target in circuit["targets"]:
                parameter = target["parameter"]
                if parameter not in SHARED_PARAMETERS:
                    continue
                records.append({
                    "gp": circuit["gp"],
                    "season": season,
                    "weather": weather,
                    "session": "ALL_SESSIONS",
                    "parameter": parameter,
                    "optimal_value": target["optimal_value"],
                    "status": "APPROVED",
                    "source_version": snapshot["version"],
                    "source": target.get("source"),
                })
    expected_count = len(OFFICIAL_GPS) * len(VALID_WEATHER) * len(SHARED_PARAMETERS)
    if len(records) != expected_count:
        raise SnapshotAdapterError(f"Expected {expected_count} shared records, found {len(records)}")
    return records


def validate_engine_calibration_v244(
    records: Iterable[Mapping[str, Any]], *, season: int
) -> list[dict[str, Any]]:
    """Require a complete, explicitly approved 216-record engine calibration."""
    normalized: list[dict[str, Any]] = []
    seen: dict[tuple[str, str, str, str], int] = {}
    for record in records:
        if not isinstance(record, Mapping) or not _ENGINE_FIELDS.issubset(record):
            raise SnapshotAdapterError("Every engine calibration row must contain all required fields")
        gp, row_season, weather = record["gp"], record["season"], record["weather"]
        session, parameter, value = record["session"], record["parameter"], record["optimal_value"]
        if gp not in OFFICIAL_GPS or row_season != season or weather not in VALID_WEATHER:
            raise SnapshotAdapterError("Engine calibration row has an unknown GP, season or weather")
        if session not in VALID_SESSIONS or parameter not in SESSION_SPECIFIC_PARAMETERS:
            raise SnapshotAdapterError("Only explicit session-specific engine targets are accepted")
        if record["status"] != "APPROVED":
            raise SnapshotAdapterError("Provisional engine targets cannot be used")
        if isinstance(value, bool) or not isinstance(value, int) or not 0 <= value <= 100:
            raise SnapshotAdapterError("Engine targets must be integer points from 0 to 100")
        key = (gp, weather, parameter, session)
        if key in seen:
            raise SnapshotAdapterError(f"Duplicate engine calibration row: {key}")
        seen[key] = value
        normalized.append(dict(record))

    expected = {
        (gp, weather, parameter, session)
        for gp in OFFICIAL_GPS
        for weather in VALID_WEATHER
        for parameter in SESSION_SPECIFIC_PARAMETERS
        for session in VALID_SESSIONS
    }
    if set(seen) != expected:
        missing = len(expected - set(seen))
        extra = len(set(seen) - expected)
        raise SnapshotAdapterError(f"Engine calibration must cover all 216 targets (missing={missing}, extra={extra})")
    for gp in OFFICIAL_GPS:
        for weather in VALID_WEATHER:
            for parameter in SESSION_SPECIFIC_PARAMETERS:
                qualifying = seen[(gp, weather, parameter, "QUALIFYING")]
                race = seen[(gp, weather, parameter, "RACE")]
                if qualifying == race:
                    raise SnapshotAdapterError(
                        f"{gp}/{weather}/{parameter} must have distinct qualifying and race optima"
                    )
    return normalized


def calculate_setup_penalty_v244(
    selected_setup: Mapping[str, Any],
    snapshots: Mapping[str, Mapping[str, Any]],
    engine_calibration_records: Iterable[Mapping[str, Any]],
    *,
    gp: str,
    season: int,
    weather: str,
    session: str,
) -> dict[str, Any]:
    """Resolve real shared targets plus approved engine targets, then call V242."""
    if weather not in VALID_WEATHER:
        raise SnapshotAdapterError("weather must be DRY, WET or SOAKED")
    shared = build_shared_target_records_v244(snapshots, season=season)
    engine = validate_engine_calibration_v244(engine_calibration_records, season=season)
    return calculate_setup_penalty_v242(
        selected_setup,
        shared + engine,
        gp=gp,
        season=season,
        weather=weather,
        session=session,
    )


__all__ = [
    "VERSION", "ENGINE_CALIBRATION_VERSION", "SnapshotAdapterError",
    "load_seed_snapshots_v244", "build_shared_target_records_v244",
    "validate_engine_calibration_v244", "calculate_setup_penalty_v244",
]
