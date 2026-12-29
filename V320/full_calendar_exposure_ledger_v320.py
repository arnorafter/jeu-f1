"""V320 — completed 18-GP × six-feature exposure ledger.

Consolidates every circuit's V174 geometry candidate with V307 telemetry
availability, without conflating geometric proxies and measured telemetry.
No missing empirical distance is imputed and no pilot coefficient is changed.
"""
from __future__ import annotations

from V307.circuit_empirical_demand_v307 import CIRCUIT_DEMAND_V307
from V310.six_feature_geometry_telemetry_crosswalk_v310 import (
    FEATURE_FIELDS, SIX_FEATURE_CROSSWALK_V310,
)

GP_COUNT = 18
FEATURE_COUNT = 6
EXPECTED_GLOBAL_M = {
    "braking_performance_strong_m": 19612.726,
    "braking_mastery_medium_m": 21871.522,
    "fast_corner_m": 16888.619,
    "slow_corner_m": 11270.847,
    "acceleration_out_corner_m": 5485.368,
    "acceleration_relaunch_m": 7954.668,
}


def build_v320_full_calendar_ledger():
    telemetry = {r["gp"]: r for r in CIRCUIT_DEMAND_V307}
    rows = []
    circuits = []
    for circuit in SIX_FEATURE_CROSSWALK_V310:
        gp = circuit["gp"]
        source = telemetry[gp]
        assigned = sum(circuit["feature_lengths_m"].values())
        unassigned = circuit["geometry_length_m"] * (
            1.0 - circuit["assigned_share_pct"] / 100.0
        )
        # V174 stores the authoritative unassigned length at portion precision;
        # derive only for a display-level conservation check, within rounding.
        geometry_delta = circuit["geometry_length_m"] - assigned - unassigned
        feature_rows = []
        for feature in FEATURE_FIELDS:
            metres = round(float(circuit["feature_lengths_m"][feature]), 3)
            row = {
                "gp": gp,
                "feature": feature,
                "geometry_candidate_m": metres,
                "geometry_status": circuit["geometry_candidate_status"],
                "telemetry_kind": source["telemetry_kind"],
                "telemetry_valid_samples": source.get("valid_samples"),
                "telemetry_distance_reference_available": (
                    source.get("brake_active_distance_pct") is not None
                    if feature.startswith("braking_")
                    else source.get("full_throttle_distance_pct") is not None
                    if feature.startswith("acceleration_")
                    else False
                ),
                "measured_feature_distance_m": None,
                "pilot_seconds": None,
                "coefficient_applied": False,
            }
            rows.append(row)
            feature_rows.append(row)
        circuits.append({
            "gp": gp,
            "geometry_length_m": circuit["geometry_length_m"],
            "reference_length_m": circuit["reference_length_m"],
            "assigned_geometry_m": round(assigned, 3),
            "unassigned_geometry_m": round(unassigned, 3),
            "assigned_share_pct": circuit["assigned_share_pct"],
            "geometry_conservation_delta_m": round(geometry_delta, 3),
            "telemetry_kind": source["telemetry_kind"],
            "feature_cells": len(feature_rows),
        })

    totals = {
        feature: round(sum(r["geometry_candidate_m"] for r in rows if r["feature"] == feature), 3)
        for feature in FEATURE_FIELDS
    }
    summary = {
        "gp_count": len(circuits),
        "feature_count": len(FEATURE_FIELDS),
        "gp_feature_cells": len(rows),
        "geometry_candidate_cells_complete": sum(r["geometry_candidate_m"] >= 0 for r in rows),
        "measured_feature_distance_cells": sum(r["measured_feature_distance_m"] is not None for r in rows),
        "telemetry_sources": {
            kind: sum(r["telemetry_kind"] == kind for r in circuits)
            for kind in ("raw", "aggregate", "geometry_only")
        },
        "geometry_feature_totals_m": totals,
        "geometry_candidates_are_validated_physics": False,
        "missing_measured_distances_imputed": False,
        "pilot_seconds_calculated": False,
        "coefficients_modified": False,
    }
    return {"summary": summary, "circuits": circuits, "rows": rows}


def validate_v320_full_calendar_ledger(report=None):
    report = report or build_v320_full_calendar_ledger()
    s = report["summary"]
    if (s["gp_count"], s["feature_count"], s["gp_feature_cells"]) != (18, 6, 108):
        raise ValueError("V320 must cover exactly 18 GPs × six features")
    if len(report["circuits"]) != 18 or len(report["rows"]) != 108:
        raise ValueError("V320 cardinality mismatch")
    if len({c["gp"] for c in report["circuits"]}) != 18:
        raise ValueError("V320 GP roster contains duplicates")
    if s["telemetry_sources"] != {"raw": 13, "aggregate": 3, "geometry_only": 2}:
        raise ValueError("V320 telemetry provenance changed")
    if s["measured_feature_distance_cells"] != 0:
        raise ValueError("Geometry candidates must not be relabelled as measured telemetry")
    if s["missing_measured_distances_imputed"] or s["pilot_seconds_calculated"] or s["coefficients_modified"]:
        raise ValueError("V320 governance invariant failed")
    for feature, expected in EXPECTED_GLOBAL_M.items():
        if abs(s["geometry_feature_totals_m"][feature] - expected) > 0.002:
            raise ValueError(f"V320 geometry total mismatch for {feature}")
    if any(abs(c["geometry_conservation_delta_m"]) > 0.15 for c in report["circuits"]):
        raise ValueError("V320 geometry length conservation exceeds rounding tolerance")
    return True


V320_REPORT = build_v320_full_calendar_ledger()
validate_v320_full_calendar_ledger(V320_REPORT)
