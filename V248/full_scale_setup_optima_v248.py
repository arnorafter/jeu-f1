"""V248-V250: reproducible geometry-normalized setup targets on the 0..100 scale.

The values are abstract game-design points, not physical measurements. Each
control is normalized independently across all 18 official circuit profiles,
so different circuits can legitimately require very low or high slider values.
"""
from __future__ import annotations

import hashlib
from typing import Any

VERSION_DRY = "V248"
PARAMETERS = (
    "front_wing", "rear_wing", "ride_height", "engine_race_mode",
    "engine_qualifying_mode", "suspension", "brake_balance", "differential",
)
RANGES = {
    "front_wing": (10, 70),
    "rear_wing": (15, 75),
    "ride_height": (10, 90),
    "engine_race_mode": (10, 90),
    "engine_qualifying_mode": (15, 95),
    "suspension": (10, 90),
    "brake_balance": (10, 90),
    "differential": (10, 90),
}
METRICS = {
    "front_wing": lambda g: .55*g["fast_corner_pct"] + .30*g["medium_corner_pct"] + .15*g["slow_corner_pct"],
    "rear_wing": lambda g: .45*g["fast_corner_pct"] + .35*g["medium_corner_pct"] + .20*g["slow_corner_pct"],
    "ride_height": lambda g: .70*g["slow_corner_pct"] + .30*g["medium_corner_pct"],
    "engine_race_mode": lambda g: .80*g["straight_pct"] + .20*g["fast_corner_pct"],
    "engine_qualifying_mode": lambda g: .65*g["straight_pct"] + .35*g["fast_corner_pct"],
    "suspension": lambda g: .65*g["fast_corner_pct"] + .35*g["medium_corner_pct"],
    "brake_balance": lambda g: .75*g["slow_corner_pct"] + .25*g["medium_corner_pct"],
    "differential": lambda g: .80*g["slow_corner_pct"] + .20*g["fast_corner_pct"],
}


def _round_half_up(value: float) -> int:
    return int(value + .5)


def build_initial_season_v248(geometries: list[dict[str, Any]]) -> dict[str, Any]:
    if len(geometries) != 18:
        raise ValueError("V248 requires exactly 18 official circuit geometries")
    result: dict[str, list[float]] = {
        parameter: [METRICS[parameter](g) for g in geometries]
        for parameter in PARAMETERS
    }
    bounds = {p: (min(values), max(values)) for p, values in result.items()}
    circuits = []
    for geometry in geometries:
        targets = []
        for parameter in PARAMETERS:
            metric = METRICS[parameter](geometry)
            metric_min, metric_max = bounds[parameter]
            low, high = RANGES[parameter]
            value = _round_half_up(low + (metric - metric_min) / (metric_max - metric_min) * (high - low))
            targets.append({
                "gp": geometry["gp"], "session": "ALL_SESSIONS",
                "parameter": parameter, "optimal_value": value,
                "unit": "setup_points_0_100", "status": "APPROVED",
                "source": "V248_GEOMETRY_NORMALIZED_GAME_DESIGN",
                "source_date": "2026-12-26", "annual_delta_points": None,
            })
        circuits.append({
            "gp": geometry["gp"], "venue": geometry["venue"],
            "geometry_status": "SIMPLIFIED_GEOMETRY_ONLY", "targets": targets,
        })
    return {
        "version": "V248", "season": 2027, "weather": "DRY",
        "unit": "setup_points_0_100",
        "derivation": "Each control is independently normalized across the 18 official circuit geometry profiles into a broad parameter-specific game range; not physical measurements.",
        "annual_change_rule": "each parameter per circuit changes independently by 2..8 points per season; prior snapshots immutable",
        "circuits": circuits,
    }


def build_next_season_v248(previous_snapshot: dict[str, Any], season: int) -> dict[str, Any]:
    """Create an immutable next-season dry snapshot with per-control 2..8 changes."""
    if previous_snapshot.get("version") != "V248" or not isinstance(previous_snapshot.get("season"), int):
        raise ValueError("V248 requires a valid prior dry snapshot")
    if season != previous_snapshot["season"] + 1:
        raise ValueError("V248 seasons must be generated consecutively")
    circuits = []
    for circuit in previous_snapshot["circuits"]:
        targets = []
        for target in circuit["targets"]:
            seed = f"V248|{season}|{circuit['gp']}|{target['parameter']}".encode("utf-8")
            digest = hashlib.sha256(seed).digest()
            magnitude = 2 + digest[0] % 7
            direction = 1 if digest[1] % 2 else -1
            old = target["optimal_value"]
            new = old + direction * magnitude
            if not 0 <= new <= 100:
                new = old - direction * magnitude
            if not 0 <= new <= 100:
                raise ValueError("V248 cannot apply annual change inside the 0..100 scale")
            targets.append({**target, "optimal_value": new, "annual_delta_points": new - old})
        circuits.append({**circuit, "targets": targets})
    return {
        **previous_snapshot, "season": season, "circuits": circuits,
        "previous_season": previous_snapshot["season"],
        "previous_season_preserved": True,
    }


def _weather_delta(parameter_index: int, circuit_index: int, weather: str) -> int:
    if weather == "WET":
        if parameter_index < 2: return 8 + circuit_index % 3
        if parameter_index == 2: return 4 + circuit_index % 2
        if parameter_index in (3, 4): return -(3 + circuit_index % 3)
        if parameter_index == 5: return -(4 + circuit_index % 2)
        if parameter_index == 6: return 2 + circuit_index % 2
        return -(5 + circuit_index % 2)
    if weather == "SOAKED":
        if parameter_index < 2: return 16 + circuit_index % 3
        if parameter_index == 2: return 10 + circuit_index % 2
        if parameter_index in (3, 4): return -(7 + circuit_index % 3)
        if parameter_index == 5: return -(9 + circuit_index % 2)
        if parameter_index == 6: return 4 + circuit_index % 2
        return -(10 + circuit_index % 2)
    raise ValueError("weather must be WET or SOAKED")


def build_weather_snapshot_v248(dry_snapshot: dict[str, Any], weather: str) -> dict[str, Any]:
    if dry_snapshot.get("version") != "V248" or len(dry_snapshot.get("circuits", [])) != 18:
        raise ValueError("Weather snapshots must derive from the approved V248 dry baseline")
    version = "V249" if weather == "WET" else "V250" if weather == "SOAKED" else None
    if version is None:
        raise ValueError("weather must be WET or SOAKED")
    circuits = []
    for circuit_index, circuit in enumerate(dry_snapshot["circuits"]):
        targets = []
        for parameter_index, target in enumerate(circuit["targets"]):
            value = max(0, min(100, target["optimal_value"] + _weather_delta(parameter_index, circuit_index, weather)))
            if parameter_index in (3, 4):
                value = max(7, value)
            targets.append({
                **target, "optimal_value": value,
                "source": version + "_WEATHER_RULES_FROM_V248",
                "weather_adjustment_points": value - target["optimal_value"],
            })
        circuits.append({**circuit, "targets": targets})
    return {
        "version": version, "season": dry_snapshot["season"], "weather": weather,
        "unit": "setup_points_0_100",
        "derivation": version + " deterministic weather adjustment from V248 dry baseline",
        "annual_change_rule": dry_snapshot["annual_change_rule"],
        "circuits": circuits,
    }


def validate_full_scale_snapshots_v248(snapshots: dict[str, dict[str, Any]]) -> dict[str, Any]:
    expected = {"DRY": "V248", "WET": "V249", "SOAKED": "V250"}
    if set(snapshots) != set(expected):
        raise ValueError("Exactly DRY, WET and SOAKED snapshots are required")
    total = []
    for weather, version in expected.items():
        snapshot = snapshots[weather]
        if snapshot.get("version") != version or len(snapshot.get("circuits", [])) != 18:
            raise ValueError(f"Invalid {weather} snapshot")
        for circuit in snapshot["circuits"]:
            if len(circuit.get("targets", [])) != 8:
                raise ValueError("Every GP must contain all eight setup controls")
            for target in circuit["targets"]:
                value = target.get("optimal_value")
                if isinstance(value, bool) or not isinstance(value, int) or not 0 <= value <= 100:
                    raise ValueError("Every optimum must be an integer from 0 to 100")
                total.append(value)
    return {
        "snapshot_count": 3, "grand_prix_count": 18,
        "targets_per_weather": 144, "total_targets": len(total),
        "minimum": min(total), "maximum": max(total),
        "below_20": sum(value < 20 for value in total),
        "above_80": sum(value > 80 for value in total),
        "full_scale_valid": True,
    }
