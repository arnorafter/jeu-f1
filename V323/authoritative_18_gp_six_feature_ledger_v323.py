"""V323 — canonical 18-GP ledger using V183 broad as the selected reference."""
from __future__ import annotations
from V321.integrated_18_gp_v183_diagnostics_v321 import build_v321_integrated_ledger
from V322.v183_authoritative_baseline_v322 import validate_v322_baseline

def build_v323_ledger():
    validate_v322_baseline()
    base = build_v321_integrated_ledger()
    rows = []
    for row in base["rows"]:
        value = row["v183_exploratory_broad_m"]
        rows.append({
            "gp": row["gp"],
            "feature": row["feature"],
            "authoritative_method": "V183" if value is not None else None,
            "selected_definition": "V183 broad" if value is not None else None,
            "authoritative_reference_distance_m": value,
            "strict_diagnostic_distance_m": row["v183_exploratory_strict_m"],
            "coverage_status": "V183_REFERENCE_AVAILABLE" if value is not None else "TELEMETRY_NOT_AVAILABLE",
            "geometry_candidate_distance_m": row.get("geometry_candidate_distance_m"),
        })
    summary = {
        "calendar_gp_count": 18,
        "features_per_gp": 6,
        "total_cells": len(rows),
        "v183_reference_cells": sum(r["authoritative_reference_distance_m"] is not None for r in rows),
        "telemetry_missing_cells": sum(r["authoritative_reference_distance_m"] is None for r in rows),
        "reference_circuits": sorted({r["gp"] for r in rows if r["authoritative_reference_distance_m"] is not None}),
        "reference_method": "V183",
        "selected_definition": "V183 broad",
        "strict_is_diagnostic_only": True,
        "no_zero_fill": True,
        "no_geometry_to_telemetry_conversion": True,
    }
    return {"summary": summary, "rows": rows}

def validate_v323_ledger(report=None):
    report = report or build_v323_ledger()
    s = report["summary"]
    if (s["calendar_gp_count"], s["features_per_gp"], s["total_cells"]) != (18, 6, 108):
        raise ValueError("V323 must contain exactly 18 GP × six features")
    if s["v183_reference_cells"] != 54 or s["telemetry_missing_cells"] != 54:
        raise ValueError("V323 must preserve the actual 9-GP V183 coverage")
    if s["reference_method"] != "V183" or s["selected_definition"] != "V183 broad":
        raise ValueError("V323 must use the authoritative V183 broad series")
    if not s["no_zero_fill"] or not s["no_geometry_to_telemetry_conversion"]:
        raise ValueError("V323 provenance guard failed")
    for row in report["rows"]:
        value = row["authoritative_reference_distance_m"]
        if value is None and row["coverage_status"] != "TELEMETRY_NOT_AVAILABLE":
            raise ValueError("Missing telemetry must remain explicitly missing")
        if value is not None and (row["authoritative_method"] != "V183" or row["selected_definition"] != "V183 broad"):
            raise ValueError("Reference value has invalid provenance")
    japan_out = next(r for r in report["rows"] if r["gp"] == "Japon" and r["feature"] == "acceleration_out_corner_m")
    if japan_out["authoritative_reference_distance_m"] != 3833.2:
        raise ValueError("Japan acceleration-out reference regressed")
    return True

if __name__ == "__main__":
    r = build_v323_ledger()
    validate_v323_ledger(r)
    print(r["summary"])
