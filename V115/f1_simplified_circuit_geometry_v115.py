"""V115 — simplified geometry profiles from the committed calibration source."""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any

DATA_FILE = Path(__file__).with_name("circuit_geometry_v115.json")


def load_simplified_circuit_geometry_v115() -> tuple[dict[str, Any], ...]:
    payload = json.loads(DATA_FILE.read_text(encoding="utf-8"))
    if payload.get("schema_version") != 1 or payload.get("profile_scope") != "geometry_only_not_race_calibration":
        raise ValueError("Unsupported V115 circuit geometry schema")
    circuits = payload.get("circuits")
    if not isinstance(circuits, list) or len(circuits) != 18:
        raise ValueError("V115 requires exactly 18 simplified circuit geometries")
    seen = set()
    for item in circuits:
        if not isinstance(item, dict) or item.get("round") in seen:
            raise ValueError("V115 circuit geometry contains an invalid or duplicate round")
        seen.add(item.get("round"))
        if not isinstance(item.get("gp"), str) or not item["gp"]:
            raise ValueError("V115 circuit geometry is missing a Grand Prix name")
        length = item.get("lap_length_km")
        if not isinstance(length, (int, float)) or not 3.0 <= length <= 8.0:
            raise ValueError("V115 circuit geometry has an invalid lap length")
        parts = [item.get(key) for key in ("straight_pct", "fast_corner_pct", "medium_corner_pct", "slow_corner_pct")]
        if any(not isinstance(value, (int, float)) or not 0 <= value <= 100 for value in parts):
            raise ValueError("V115 circuit geometry has invalid segment percentages")
        if abs(sum(parts) - 100.0) > 0.15:
            raise ValueError("V115 circuit geometry segment percentages do not sum to 100")
        if item.get("profile_status") != "simplified_geometry_only":
            raise ValueError("V115 circuit profile status must remain explicitly simplified")
    return tuple(circuits)


__all__ = ["load_simplified_circuit_geometry_v115"]
