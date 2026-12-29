"""V321 — integrated 18-GP ledger with V183 empirical diagnostics.

Geometry candidates (V320) remain separate from exploratory V183 telemetry
volumes. The latter are not production measurements or pilot-score inputs.
"""
from __future__ import annotations
import json
from pathlib import Path
from V320.full_calendar_exposure_ledger_v320 import build_v320_full_calendar_ledger

ROOT = Path(__file__).resolve().parents[1]
V183_PATH = ROOT / "V183" / "v183_event_definition_comparison_v183.json"
FEATURES = (
    "strong_braking", "medium_braking", "fast_corner",
    "slow_corner", "acceleration_out_corner", "acceleration_relaunch",
)
GP_TO_V183 = {
    "Australia": "australia",
    "Autriche": "austria",
    "Espagne": "barcelona",
    "Brazil": "brazil",
    "Canada": "canada",
    "China": "china",
    "Japon": "japan",
    "Mexico": "mexico",
    "États-Unis": "austin",
}
STRICT_KEY = {
    "braking_performance_strong": "strong_braking",
    "braking_mastery_medium": "medium_braking",
    "fast_corner": "fast_corner",
    "slow_corner": "slow_corner",
    "acceleration_out_corner": "acceleration_out",
    "acceleration_relaunch": "acceleration_relaunch",
}
BROAD_KEY = STRICT_KEY.copy()

def build_v321_integrated_ledger():
    base = build_v320_full_calendar_ledger()
    empirical = json.loads(V183_PATH.read_text(encoding="utf-8"))
    by_circuit = {row["circuit"]: row for row in empirical["circuits"]}
    rows = []
    for row in base["rows"]:
        gp = row["gp"]
        circuit = GP_TO_V183.get(gp)
        source = by_circuit.get(circuit) if circuit else None
        feature = row["feature"]
        key = feature.removesuffix("_m")
        strict = source["strict"].get(STRICT_KEY[key]) if source else None
        broad = source["broad"].get(STRICT_KEY[key]) if source else None
        rows.append({
            **row,
            "v183_exploratory_strict_m": strict,
            "v183_exploratory_broad_m": broad,
            "v183_circuit": circuit,
            "empirical_status": "EXPLORATORY_NOT_PRODUCTION" if source else "NO_V183_CIRCUIT_RESULT",
        })
    circuits = base["circuits"]
    summary = {
        **base["summary"],
        "v183_circuits_present_in_18_gp_ledger": len(by_circuit),
        "v183_diagnostic_cells": sum(r["v183_exploratory_strict_m"] is not None for r in rows),
        "v183_missing_gp_cells": sum(r["v183_exploratory_strict_m"] is None for r in rows),
        "production_measured_cells": sum(r["measured_feature_distance_m"] is not None for r in rows),
        "v183_strict_and_broad_are_production_inputs": False,
        "pilot_seconds_calculated": False,
        "coefficients_modified": False,
    }
    return {"summary": summary, "circuits": circuits, "rows": rows}

def validate_v321_integrated_ledger(report=None):
    report = report or build_v321_integrated_ledger()
    s = report["summary"]
    if (s["gp_count"], s["feature_count"], s["gp_feature_cells"]) != (18, 6, 108):
        raise ValueError("V321 must retain 18 GP × six features")
    if s["v183_circuits_present_in_18_gp_ledger"] != 9:
        raise ValueError("V321 V183 circuit provenance mismatch")
    if s["v183_diagnostic_cells"] != 54 or s["v183_missing_gp_cells"] != 54:
        raise ValueError("V321 must preserve V183 partial coverage without imputation")
    if s["production_measured_cells"] != 0:
        raise ValueError("Exploratory V183 results cannot become production measurements")
    if s["v183_strict_and_broad_are_production_inputs"] or s["pilot_seconds_calculated"] or s["coefficients_modified"]:
        raise ValueError("V321 governance invariant failed")
    for row in report["rows"]:
        if row["v183_exploratory_strict_m"] is None:
            if row["v183_exploratory_broad_m"] is not None:
                raise ValueError("V321 broad result without strict result")
        elif row["empirical_status"] != "EXPLORATORY_NOT_PRODUCTION":
            raise ValueError("V321 exploratory provenance label missing")
    return True

if __name__ == "__main__":
    report = build_v321_integrated_ledger()
    validate_v321_integrated_ledger(report)
    print(json.dumps({"summary": report["summary"]}, ensure_ascii=False, indent=2))
