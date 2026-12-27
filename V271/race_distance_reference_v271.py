"""V271 — explicit per-lap geometry reference for all 18 validated GPs.

Circuit lap length is geometry, not race distance. A total race distance is
returned only when the caller supplies an explicit lap count; this module does
not choose or infer the number of laps for any Grand Prix.
"""
from __future__ import annotations

import math
from typing import Any

from V114.f1_new_game_setup_v114 import OFFICIAL_GPS
from V115.f1_simplified_circuit_geometry_v115 import load_simplified_circuit_geometry_v115


def build_race_distance_reference_v271() -> tuple[dict[str, Any], ...]:
    """Return all 18 measured/simplified lap lengths without assigning race laps."""
    rows = tuple(load_simplified_circuit_geometry_v115())
    supplied = tuple(row.get("gp") for row in rows)
    if supplied != OFFICIAL_GPS:
        raise ValueError("V271 geometry must cover all 18 official GP in calendar order")
    result = []
    for row in rows:
        km = row.get("lap_length_km")
        metres = row.get("lap_length_m")
        if (
            isinstance(km, bool) or not isinstance(km, (int, float))
            or not math.isfinite(km) or km <= 0
            or isinstance(metres, bool) or not isinstance(metres, (int, float))
            or not math.isfinite(metres) or metres <= 0
            or abs(float(km) * 1000.0 - float(metres)) > 0.01
        ):
            raise ValueError(f"V271 invalid lap geometry for {row.get('gp')!r}")
        result.append({
            "round": row["round"],
            "gp": row["gp"],
            "venue": row["venue"],
            "lap_length_km": float(km),
            "lap_length_m": float(metres),
            "geometry_status": row.get("profile_status", "unspecified"),
            "source": row.get("source"),
            "race_laps": None,
            "race_distance_km": None,
            "status": "lap_geometry_available_race_laps_not_assigned",
        })
    return tuple(result)


def calculate_explicit_race_distance_km_v271(gp: str, race_laps: int) -> float:
    """Multiply a caller-supplied lap count by geometry; never infer race_laps."""
    if gp not in OFFICIAL_GPS:
        raise ValueError(f"V271 unknown Grand Prix: {gp!r}")
    if type(race_laps) is not int or not 3 <= race_laps <= 200:
        raise ValueError("V271 race_laps must be an explicit integer from 3 to 200")
    row = next(item for item in build_race_distance_reference_v271() if item["gp"] == gp)
    return round(row["lap_length_km"] * race_laps, 6)


__all__ = ["build_race_distance_reference_v271", "calculate_explicit_race_distance_km_v271"]
