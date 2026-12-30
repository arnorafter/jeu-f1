"""V310 — canonical 18-GP six-feature telemetry exposure matrix."""
from __future__ import annotations
import json
from pathlib import Path
from typing import Any
from V114.f1_new_game_setup_v114 import OFFICIAL_GPS

VERSION = "V310"
ROOT = Path(__file__).resolve().parents[1]
V174_PATH = ROOT / "V174" / "telemetry_exposure_diagnostic_v174.json"
V309_PATH = ROOT / "V309" / "missing_circuit_exposures_v309.json"
V308_PATH = ROOT / "V308" / "historical_german_exposures_v308.json"
V174_MAP = {
    "Abu Dhabi": "Abu Dhabi", "Austin / COTA": "États-Unis", "Austria": "Autriche",
    "Barcelona": "Espagne", "Canada": "Canada", "Imola": "Imola",
    "Japan / Suzuka": "Japon", "Monza": "Monza", "Bahrain": "Bahreïn",
    "Silverstone": "Silverstone", "Spa-Francorchamps": "Belgique",
}

def _metric(row: dict[str, Any], key: str) -> float:
    value = row.get(key)
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError(f"V310 missing or invalid metric {key}")
    return float(value)

def build_complete_18_gp_exposure_matrix_v310(
    v174: dict[str, Any] | None = None,
    v309: dict[str, Any] | None = None,
    v308: dict[str, Any] | None = None,
) -> dict[str, Any]:
    if v174 is None: v174 = json.loads(V174_PATH.read_text(encoding="utf-8"))
    if v309 is None: v309 = json.loads(V309_PATH.read_text(encoding="utf-8"))
    if v308 is None: v308 = json.loads(V308_PATH.read_text(encoding="utf-8"))
    if v174.get("version") != "V174" or v309.get("version") != "V309" or v308.get("version") != "V308":
        raise ValueError("V310 requires the pinned V174/V309/V308 source reports")
    if len(v174.get("circuits", [])) != 11 or len(v309.get("circuits", [])) != 5 or len(v308.get("circuits", [])) != 2:
        raise ValueError("V310 source report counts must be 11 + 5 + 2")
    if v309.get("sources", {}).get("telemetry_sha256") != "75838d7300ce70f2d9df8c7f91f81635db43925b489dc131535e4e2acfff94de":
        raise ValueError("V310 V309 telemetry archive fingerprint mismatch")
    if v309.get("sources", {}).get("weather_sha256") != "cf65f98ae2b3612ab066eace5baac57573531b94406449a5737bcf3a2f9a5d10":
        raise ValueError("V310 V309 weather archive fingerprint mismatch")
    if v308.get("source_commits", {}).get("2019") != "71871ce0e4c1d24489a328a568f11ce3b8d386bb":
        raise ValueError("V310 Hockenheim source commit mismatch")
    if v308.get("source_commits", {}).get("2020") != "3b0db1211fbd7dbadc87a8c680a2ac070a02224a":
        raise ValueError("V310 Nürburgring source commit mismatch")
    rows: dict[str, dict[str, Any]] = {}
    def add(gp: str, source: str, row: dict[str, Any], weather: str,
            laps: int, drivers: int, coverage: float,
            metrics: dict[str, float], opportunities: float) -> None:
        if gp not in OFFICIAL_GPS or gp in rows:
            raise ValueError(f"V310 duplicate or non-official GP: {gp!r}")
        if row.get("status", "diagnostic_extraction") != "diagnostic_extraction":
            raise ValueError(f"V310 source row is not a diagnostic extraction: {gp}")
        if laps < 30 or drivers < 18 or not 65 <= coverage <= 100:
            raise ValueError(f"V310 sample/coverage gate failed for {gp}")
        if any(value < 0 for value in metrics.values()) or opportunities < 0:
            raise ValueError(f"V310 negative feature exposure for {gp}")
        rows[gp] = {
            "game_gp": gp, "source_version": source, "weather_status": weather,
            "laps": laps, "instrumented_drivers": drivers, "median_coverage_pct": coverage,
            "feature_events_per_lap": metrics, "slow_corner_exit_opportunities_per_lap": opportunities,
            "AP_capture_pct": 100.0 * metrics["AP"] / opportunities if opportunities else 0.0,
        }
    for source_row in v174["circuits"]:
        gp = V174_MAP.get(source_row.get("circuit"))
        if gp is None: raise ValueError(f"V310 unknown V174 mapping {source_row.get('circuit')!r}")
        metrics = {k: _metric(source_row, f"{k}_events_per_lap") for k in ("FP","FM","VR","VL","AP","AM")}
        add(gp, "V174", source_row, source_row.get("weather_status", "unknown"),
            int(source_row["laps"]), int(source_row["drivers"]),
            float(source_row["median_coverage_pct"]), metrics,
            _metric(source_row, "slow_corner_exit_opportunities_per_lap"))
    for source_row in v309["circuits"]:
        mapping = {
            "strong_braking_events_per_lap":"FP", "medium_braking_events_per_lap":"FM",
            "fast_corner_events_per_lap":"VR", "slow_corner_events_per_lap":"VL",
            "accel_after_slow_corner_events_per_lap":"AP", "accel_after_fast_corner_events_per_lap":"AM",
        }
        metrics = {feature: _metric(source_row, field) for field, feature in mapping.items()}
        gp = source_row["official_gp"]
        add(gp, "V309", source_row, source_row["weather_status"],
            int(source_row["laps"]), int(source_row["drivers"]),
            float(source_row["median_coverage_pct"]), metrics,
            _metric(source_row, "slow_corner_exit_opportunities_per_lap"))
    for source_row in v308["circuits"]:
        mapping = {
            "strong_braking_events_per_lap":"FP", "medium_braking_events_per_lap":"FM",
            "fast_corner_events_per_lap":"VR", "slow_corner_events_per_lap":"VL",
            "accel_after_slow_corner_events_per_lap":"AP", "accel_after_fast_corner_events_per_lap":"AM",
        }
        metrics = {feature: _metric(source_row, field) for field, feature in mapping.items()}
        gp = source_row["official_gp"]
        weather_audit = source_row["weather_audit"]
        if weather_audit.get("weather_unmatched_laps_excluded") != 0:
            raise ValueError(f"V310 weather alignment incomplete for {gp}")
        add(gp, "V308", source_row, "verified_dry_historical",
            int(source_row["laps"]), int(source_row["drivers"]),
            float(source_row["median_coverage_pct"]), metrics,
            _metric(source_row, "slow_corner_events_per_lap"))
    missing = [gp for gp in OFFICIAL_GPS if gp not in rows]
    if missing or len(rows) != 18:
        raise ValueError(f"V310 expected all 18 official circuits; missing={missing}")
    dry = sum(r["weather_status"] in ("verified_dry", "verified_dry_historical") for r in rows.values())
    unverified = sum(r["weather_status"] == "weather_unverified" for r in rows.values())
    mixed = sum(r["weather_status"] == "mixed_weather_not_filterable" for r in rows.values())
    ap_events = sum(r["feature_events_per_lap"]["AP"] for r in rows.values())
    ap_opportunities = sum(r["slow_corner_exit_opportunities_per_lap"] for r in rows.values())
    return {
        "version": VERSION,
        "official_game_circuit_count": 18,
        "covered_circuit_count": len(rows),
        "missing_official_circuits": missing,
        "source_counts": {"V174": 11, "V309": 5, "V308": 2},
        "weather_quality_counts": {"verified_dry": dry, "weather_unverified": unverified, "mixed_weather_not_filterable": mixed},
        "total_selected_laps": sum(r["laps"] for r in rows.values()),
        "total_instrumented_driver_samples_by_gp": sum(r["instrumented_drivers"] for r in rows.values()),
        "AP_events_per_lap_sum": ap_events,
        "AP_slow_corner_exit_opportunities_per_lap_sum": ap_opportunities,
        "AP_capture_pct": 100.0 * ap_events / ap_opportunities if ap_opportunities else 0.0,
        "AP_detector_ready_for_coefficient_freeze": False,
        "telemetry_drivers_joined_to_game_roster": False,
        "pilot_seconds_calculated": False,
        "production_coefficients_changed": False,
        "per_circuit": [rows[gp] for gp in OFFICIAL_GPS],
    }

__all__ = ["VERSION", "build_complete_18_gp_exposure_matrix_v310"]
