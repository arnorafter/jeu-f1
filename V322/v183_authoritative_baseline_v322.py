"""V322 — governance for the authoritative V183 six-feature baseline."""
from __future__ import annotations
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "V183" / "v183_event_definition_comparison_v183.json"

def build_v322_baseline():
    data = json.loads(SOURCE.read_text(encoding="utf-8"))
    circuits = {row["circuit"]: row for row in data["circuits"]}
    japan = circuits["japan"]
    # V183 broad is the selected production definition; strict is retained
    # as a diagnostic sensitivity series, never mixed into broad totals.
    selected = {
        name: {
            "strong_braking_m": row["broad"]["strong_braking"],
            "medium_braking_m": row["broad"]["medium_braking"],
            "fast_corner_m": row["broad"]["fast_corner"],
            "slow_corner_m": row["broad"]["slow_corner"],
            "acceleration_out_m": row["broad"]["acceleration_out"],
            "acceleration_relaunch_m": row["broad"]["acceleration_relaunch"],
        }
        for name, row in circuits.items()
    }
    return {
        "version": "V322",
        "authoritative_method": "V183",
        "selected_acceleration_definition": "V183 broad",
        "strict_definition_status": "DIAGNOSTIC_ONLY",
        "legacy_v177_v178_status": "HISTORICAL_COMPARISON_ONLY",
        "calendar_gp_count": 18,
        "v183_telemetry_circuit_count": len(circuits),
        "v183_telemetry_lap_count": data["scope"]["laps"],
        "production_telemetry_coverage_gp": sorted(circuits),
        "uncovered_gp_count": 18 - len(circuits),
        "selected_v183_broad_by_circuit": selected,
        "japan_zero_guard": {
            "acceleration_out_m": japan["broad"]["acceleration_out"],
            "acceleration_relaunch_m": japan["broad"]["acceleration_relaunch"],
        },
        "no_imputation": True,
        "no_pilot_seconds": True,
        "no_v4_coefficient_changes": True,
        "no_pilot_score_changes": True,
    }

def validate_v322_baseline(report=None):
    report = report or build_v322_baseline()
    if report["authoritative_method"] != "V183":
        raise ValueError("V183 must remain the authoritative method")
    if report["selected_acceleration_definition"] != "V183 broad":
        raise ValueError("V183 broad must remain the selected definition")
    if report["calendar_gp_count"] != 18 or report["v183_telemetry_circuit_count"] != 9:
        raise ValueError("Do not confuse the 18-GP calendar with V183 telemetry coverage")
    if report["uncovered_gp_count"] != 9 or len(report["selected_v183_broad_by_circuit"]) != 9:
        raise ValueError("Missing GP telemetry must remain explicitly uncovered")
    japan = report["japan_zero_guard"]
    if japan["acceleration_out_m"] <= 0 or japan["acceleration_relaunch_m"] <= 0:
        raise ValueError("Japan V183 broad acceleration zones must not regress to V178 zero values")
    if not all(report[k] for k in ("no_imputation", "no_pilot_seconds", "no_v4_coefficient_changes", "no_pilot_score_changes")):
        raise ValueError("V322 governance guard failed")
    return True

if __name__ == "__main__":
    report = build_v322_baseline()
    validate_v322_baseline(report)
    print(json.dumps(report, ensure_ascii=False, indent=2))
