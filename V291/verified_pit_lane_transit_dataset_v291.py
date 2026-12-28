"""Strict reader for V291 raw transit evidence; never a V264 pit-loss source."""
from __future__ import annotations
import json
import math
from pathlib import Path
from typing import Any
from V114.f1_new_game_setup_v114 import OFFICIAL_GPS


def load_pit_lane_transit_reference_v291() -> dict[str, dict[str, Any]]:
    path = Path(__file__).with_name("pit_lane_transit_reference_v291.json")
    data = json.loads(path.read_text(encoding="utf-8"))
    if data.get("reference_version") != "V291":
        raise ValueError("V291 reference version mismatch")
    if data.get("complete") is not False:
        raise ValueError("V291 raw transit reference must not claim complete 18-GP coverage")
    records = data.get("records")
    if not isinstance(records, list) or tuple(row.get("gp") for row in records) != OFFICIAL_GPS:
        raise ValueError("V291 transit reference must follow the exact 18-GP calendar")
    result = {}
    for row in records:
        gp = row["gp"]
        if row.get("session") != "R":
            raise ValueError(f"V291 {gp} must use Race session")
        if row.get("status") == "available":
            value = row.get("pit_lane_transit_s")
            if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value) or value <= 0:
                raise ValueError(f"V291 {gp} has invalid transit duration")
            if type(row.get("sample_count")) is not int or row["sample_count"] < 1:
                raise ValueError(f"V291 {gp} has no paired observations")
            if "pit_lane_loss_s" in row:
                raise ValueError(f"V291 {gp} must not masquerade transit as engine pit loss")
        elif row.get("status") == "unavailable":
            if row.get("pit_lane_transit_s") is not None or row.get("sample_count") != 0:
                raise ValueError(f"V291 {gp} unavailable record must remain empty")
        else:
            raise ValueError(f"V291 {gp} has unknown status")
        result[gp] = dict(row)
    if sum(row["status"] == "available" for row in result.values()) != data.get("successful_gp_count"):
        raise ValueError("V291 success count is inconsistent")
    return result


__all__ = ["load_pit_lane_transit_reference_v291"]
