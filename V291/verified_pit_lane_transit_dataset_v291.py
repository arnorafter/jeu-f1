"""Strict reader for V291 raw pit-passage evidence; never a V264 pit-loss source."""
from __future__ import annotations
import json
import math
from pathlib import Path
from typing import Any
from V114.f1_new_game_setup_v114 import OFFICIAL_GPS


def load_pit_lane_transit_reference_v291() -> dict[str, dict[str, Any]]:
    path = Path(__file__).with_name("pit_lane_transit_reference_v291.json")
    data = json.loads(path.read_text(encoding="utf-8"))
    if data.get("reference_version") != "V291" or data.get("complete") is not False:
        raise ValueError("V291 reference must remain explicitly incomplete for transit coverage")
    records = data.get("records")
    if not isinstance(records, list) or tuple(row.get("gp") for row in records) != OFFICIAL_GPS:
        raise ValueError("V291 reference must follow the exact 18-GP calendar")
    result: dict[str, dict[str, Any]] = {}
    for row in records:
        gp = row["gp"]
        if row.get("session") != "R":
            raise ValueError(f"V291 {gp} must use Race session")
        total = row.get("pit_lane_total_duration_s")
        if isinstance(total, bool) or not isinstance(total, (int, float)) or not math.isfinite(total) or total <= 0:
            raise ValueError(f"V291 {gp} has invalid total pit-passage duration")
        if type(row.get("sample_count")) is not int or row["sample_count"] < 1:
            raise ValueError(f"V291 {gp} has no pit-passage observations")
        if row.get("status") == "transit_available":
            transit, stationary = row.get("pit_lane_transit_s"), row.get("pit_stop_stationary_s")
            if any(isinstance(v, bool) or not isinstance(v, (int, float)) or not math.isfinite(v) or v <= 0
                   for v in (transit, stationary)):
                raise ValueError(f"V291 {gp} has invalid transit/stationary values")
        elif row.get("status") == "total_only":
            if row.get("pit_lane_transit_s") is not None or row.get("pit_stop_stationary_s") is not None:
                raise ValueError(f"V291 {gp} total-only source must not fabricate a transit split")
        else:
            raise ValueError(f"V291 {gp} has unknown status")
        if "pit_lane_loss_s" in row:
            raise ValueError(f"V291 {gp} must not masquerade raw transit as engine pit loss")
        if not isinstance(row.get("source_url"), str) or not row["source_url"].startswith("https://"):
            raise ValueError(f"V291 {gp} has no source URL")
        result[gp] = dict(row)
    if len(result) != data.get("total_duration_gp_count") or sum(
        row["status"] == "transit_available" for row in result.values()
    ) != data.get("transit_gp_count"):
        raise ValueError("V291 coverage counts are inconsistent")
    return result


__all__ = ["load_pit_lane_transit_reference_v291"]
