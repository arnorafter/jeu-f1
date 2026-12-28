"""V306 — geometric support audit, explicitly not telemetry."""
from __future__ import annotations
import json
import math
from pathlib import Path
from typing import Any
from V114.f1_new_game_setup_v114 import OFFICIAL_GPS
from V305.v2_matrix_readiness_audit_v305 import audit_v2_matrix_readiness_v305

VERSION = "V306"
GEOMETRY_PATH = Path(__file__).with_name("geometry_support_v306.json")
NUMERIC_FIELDS = (
    "calculated_length_m", "reference_length_m", "length_deviation_pct",
    "fast_corner_m", "medium_corner_m", "slow_corner_m",
    "estimated_braking_zone_m", "estimated_traction_zone_m", "portions_total",
    "fast_corner_portions", "medium_corner_portions", "slow_corner_portions",
    "braking_flag_portions", "traction_flag_portions",
)
NONNEGATIVE_FIELDS = set(NUMERIC_FIELDS) - {"length_deviation_pct"}

def audit_v2_geometric_support_v306(data: dict[str, Any] | None = None) -> dict[str, Any]:
    """Crosswalk full-calendar geometry and preserve the separate telemetry gap."""
    if data is None:
        data = json.loads(GEOMETRY_PATH.read_text(encoding="utf-8"))
    rows = data.get("circuits")
    if not isinstance(rows, list):
        raise ValueError("V306 geometry source must contain a circuits list")
    by_gp: dict[str, dict[str, Any]] = {}
    for row in rows:
        gp = row.get("game_gp")
        if gp not in OFFICIAL_GPS:
            raise ValueError(f"V306 unexpected official GP mapping: {gp!r}")
        if gp in by_gp:
            raise ValueError(f"V306 duplicate geometry mapping: {gp}")
        for field in NUMERIC_FIELDS:
            value = row.get(field)
            if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value):
                raise ValueError(f"V306 {gp}: invalid geometry field {field}")
            # Length deviation is signed by definition; all physical lengths and counts are nonnegative.
            if field in NONNEGATIVE_FIELDS and value < 0:
                raise ValueError(f"V306 {gp}: negative geometry field {field}")
        if row["reference_length_m"] <= 0 or row["portions_total"] <= 0:
            raise ValueError(f"V306 {gp}: invalid reference length or portion count")
        if abs(row["length_deviation_pct"]) > 0.4:
            raise ValueError(f"V306 {gp}: geometry length deviation exceeds 0.4%")
        by_gp[gp] = row
    missing = [gp for gp in OFFICIAL_GPS if gp not in by_gp]
    if missing or len(by_gp) != 18:
        raise ValueError(f"V306 geometry must cover exact 18-GP calendar; missing={missing}")
    telemetry = audit_v2_matrix_readiness_v305()
    if telemetry["game_circuit_count"] != 18:
        raise ValueError("V306 telemetry audit calendar differs from official 18-GP calendar")
    return {
        "version": VERSION,
        "official_game_circuit_count": 18,
        "geometry_circuit_count": len(by_gp),
        "geometry_coverage_complete": True,
        "max_absolute_geometry_length_deviation_pct": max(abs(float(r["length_deviation_pct"])) for r in by_gp.values()),
        "total_geometry_portions": sum(int(r["portions_total"]) for r in by_gp.values()),
        "telemetry_circuit_count": telemetry["circuits_with_v174_exposure"],
        "telemetry_missing_circuit_count": telemetry["circuits_missing_exposure"],
        "telemetry_missing_game_gps": telemetry["missing_game_gps"],
        "geometry_is_telemetry": False,
        "event_counts_inferred": False,
        "chrono_seconds_calculated": False,
        "production_coefficients_changed": False,
        "per_circuit_geometry": [
            {
                "game_gp": gp, "source_circuit": by_gp[gp]["source_circuit"],
                "geometry_source": by_gp[gp]["geometry_source"],
                "length_deviation_pct": by_gp[gp]["length_deviation_pct"],
                "portions_total": by_gp[gp]["portions_total"],
                "fast_corner_m": by_gp[gp]["fast_corner_m"],
                "medium_corner_m": by_gp[gp]["medium_corner_m"],
                "slow_corner_m": by_gp[gp]["slow_corner_m"],
                "estimated_braking_zone_m": by_gp[gp]["estimated_braking_zone_m"],
                "estimated_traction_zone_m": by_gp[gp]["estimated_traction_zone_m"],
            }
            for gp in OFFICIAL_GPS
        ],
    }

__all__ = ["VERSION", "audit_v2_geometric_support_v306"]
