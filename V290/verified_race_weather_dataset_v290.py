"""Validated, immutable V290 weather reference captured from CI artifact."""
from __future__ import annotations

import json
import math
from pathlib import Path
from typing import Any

from V114.f1_new_game_setup_v114 import OFFICIAL_GPS


def load_verified_race_weather_reference_v290() -> dict[str, dict[str, Any]]:
    """Load the 18-GP verified dataset and reject incomplete or malformed records."""
    path = Path(__file__).with_name("race_weather_reference_v290.json")
    payload = json.loads(path.read_text(encoding="utf-8"))
    if payload.get("reference_version") != "V290" or payload.get("complete") is not True:
        raise ValueError("V290 weather reference is not marked complete")
    records = payload.get("records")
    if not isinstance(records, list) or len(records) != 18:
        raise ValueError("V290 weather reference must contain exactly 18 records")
    if payload.get("successful_gp_count") != 18 or payload.get("failed_gp_count") != 0:
        raise ValueError("V290 weather reference success/failure counts are inconsistent")
    if tuple(row.get("gp") for row in records if isinstance(row, dict)) != OFFICIAL_GPS:
        raise ValueError("V290 weather reference must match the exact official 18-GP calendar")
    result: dict[str, dict[str, Any]] = {}
    for row in records:
        gp = row["gp"]
        if row.get("session") != "R":
            raise ValueError(f"V290 {gp} weather must come from the Race session")
        if type(row.get("season_year")) is not int or row["season_year"] < 2019:
            raise ValueError(f"V290 {gp} has an invalid reference year")
        for key, low, high in (("air_temp_c", -20.0, 60.0), ("track_temp_c", -20.0, 80.0)):
            value = row.get(key)
            if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value):
                raise ValueError(f"V290 {gp} has invalid {key}")
            if not low <= value <= high:
                raise ValueError(f"V290 {gp} {key} is outside the approved physical range")
        if type(row.get("sample_count")) is not int or row["sample_count"] < 1:
            raise ValueError(f"V290 {gp} has no weather observations")
        if not isinstance(row.get("source"), str) or not row["source"]:
            raise ValueError(f"V290 {gp} has no source provenance")
        if not isinstance(row.get("source_url"), str) or not row["source_url"].startswith("https://"):
            raise ValueError(f"V290 {gp} has no valid source URL")
        result[gp] = dict(row)
    return result


__all__ = ["load_verified_race_weather_reference_v290"]
