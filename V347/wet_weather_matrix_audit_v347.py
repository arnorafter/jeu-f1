"""V347 — auditable summaries for the V346 controlled wet-weather matrix."""
from __future__ import annotations
import math
from typing import Any, Mapping
from V114.f1_new_game_setup_v114 import OFFICIAL_GPS
from V346.wet_weather_scenario_matrix_v346 import SCENARIO_PROFILES
VERSION = "V347"
DIAGNOSTIC_NOTE = ("Cross-model alignment compares exploratory V46 research families with "
                   "approved V255 window candidates; it is not an accuracy score or a rule.")

class WetWeatherMatrixAuditErrorV347(ValueError):
    """Invalid V346 matrix supplied to the V347 audit."""

def _finite_number(value: Any) -> bool:
    return not isinstance(value, bool) and isinstance(value, (int, float)) and math.isfinite(value)

def _summarize_case(gp: str, profile: str, report: Mapping[str, Any]) -> dict[str, Any]:
    laps = report.get("laps")
    if not isinstance(laps, list) or not laps:
        raise WetWeatherMatrixAuditErrorV347(f"{gp}/{profile}: missing lap rows")
    if report.get("lap_count") != len(laps):
        raise WetWeatherMatrixAuditErrorV347(f"{gp}/{profile}: lap_count mismatch")
    water, rainfall, alignment = [], 0, 0
    for expected_lap, row in enumerate(laps, 1):
        if not isinstance(row, Mapping) or row.get("lap") != expected_lap:
            raise WetWeatherMatrixAuditErrorV347(f"{gp}/{profile}: invalid lap order")
        value = row.get("research_water_state")
        if not _finite_number(value) or not 0.0 <= value <= 1.0:
            raise WetWeatherMatrixAuditErrorV347(f"{gp}/{profile}: water state outside 0..1")
        if row.get("rainfall") not in ("RAIN", "NONE"):
            raise WetWeatherMatrixAuditErrorV347(f"{gp}/{profile}: invalid rainfall flag")
        if row.get("cross_model_window_alignment") not in ("ALIGNED", "DIVERGENT"):
            raise WetWeatherMatrixAuditErrorV347(f"{gp}/{profile}: invalid alignment flag")
        water.append(float(value))
        rainfall += int(row["rainfall"] == "RAIN")
        alignment += int(row["cross_model_window_alignment"] == "ALIGNED")
    transitions = report.get("research_compound_transition_count")
    if type(transitions) is not int or transitions < 0:
        raise WetWeatherMatrixAuditErrorV347(f"{gp}/{profile}: invalid transition count")
    return {
        "gp": gp, "profile": profile, "lap_count": len(laps),
        "rain_lap_count": rainfall, "peak_research_water": round(max(water), 4),
        "final_research_water": round(water[-1], 4),
        "research_compound_transition_count": transitions,
        "cross_model_aligned_lap_count": alignment,
        "cross_model_alignment_pct": round(100.0 * alignment / len(laps), 2),
    }

def audit_wet_weather_matrix_v347(matrix: Mapping[str, Any]) -> dict[str, Any]:
    """Validate all 72 V346 cases and report transparent per-case/profile ranges."""
    if not isinstance(matrix, Mapping) or matrix.get("version") != "V346":
        raise WetWeatherMatrixAuditErrorV347("input must be a V346 scenario matrix")
    reports = matrix.get("reports_by_gp")
    if not isinstance(reports, Mapping) or set(reports) != set(OFFICIAL_GPS):
        raise WetWeatherMatrixAuditErrorV347("matrix must contain exactly the 18 official GPs")
    if matrix.get("case_count") != 72 or matrix.get("gp_count") != 18:
        raise WetWeatherMatrixAuditErrorV347("V346 matrix metadata must describe 72 cases and 18 GPs")
    cases = []
    for gp in OFFICIAL_GPS:
        by_profile = reports[gp]
        if not isinstance(by_profile, Mapping) or set(by_profile) != set(SCENARIO_PROFILES):
            raise WetWeatherMatrixAuditErrorV347(f"{gp}: expected all four V346 profiles")
        for profile in SCENARIO_PROFILES:
            cases.append(_summarize_case(gp, profile, by_profile[profile]))
    if len(cases) != 72:
        raise WetWeatherMatrixAuditErrorV347("expected exactly 72 scenario cases")
    profile_summaries = {}
    for profile in SCENARIO_PROFILES:
        rows = [row for row in cases if row["profile"] == profile]
        profile_summaries[profile] = {
            "case_count": len(rows), "total_laps": sum(r["lap_count"] for r in rows),
            "total_rain_laps": sum(r["rain_lap_count"] for r in rows),
            "mean_peak_research_water": round(sum(r["peak_research_water"] for r in rows) / len(rows), 4),
            "min_peak_research_water": min(r["peak_research_water"] for r in rows),
            "max_peak_research_water": max(r["peak_research_water"] for r in rows),
            "mean_research_compound_transitions": round(sum(r["research_compound_transition_count"] for r in rows) / len(rows), 3),
            "mean_cross_model_alignment_pct": round(sum(r["cross_model_alignment_pct"] for r in rows) / len(rows), 2),
        }
    return {
        "version": VERSION, "source_version": "V346", "gp_count": 18,
        "profile_count": 4, "case_count": 72, "cases": cases,
        "profile_summaries": profile_summaries, "diagnostic_note": DIAGNOSTIC_NOTE,
        "research_only": True, "research_coefficients_promoted_to_game_rules": False,
        "approved_v255_windows_modified": False, "production_race_engine_modified": False,
        "final_compound_choice_available": False,
    }

__all__ = ["VERSION", "DIAGNOSTIC_NOTE", "WetWeatherMatrixAuditErrorV347", "audit_wet_weather_matrix_v347"]
