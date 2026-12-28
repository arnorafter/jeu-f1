"""V305 — audit the evidence needed to reproduce the selected V2 18x18 chrono matrix.

This is deliberately a coverage/readiness audit, not a substitute calibration.
V174 telemetry is instrumentation evidence from 2024 drivers, not game-driver data.
No missing circuit exposure is imputed and no seconds are calculated here.
"""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from V114.f1_new_game_setup_v114 import OFFICIAL_GPS
from V304.driver_chronometric_v2_v304 import (
    CHRONO_TRAITS, COEFFICIENTS_V2, DRIVER_SCORES_V2,
)

VERSION = "V305"
DIAGNOSTIC_PATH = Path(__file__).with_name("telemetry_exposure_diagnostic_v174.json")
TRAIT_TO_EVIDENCE = {
    "FP": ("FP_events_per_lap", "strong_braking"),
    "FM": ("FM_events_per_lap", "medium_braking"),
    "VR": ("VR_events_per_lap", "fast_corner"),
    "VL": ("VL_events_per_lap", "slow_corner"),
    "AP": ("AP_events_per_lap", "accel_after_slow_corner"),
    "AM": ("AM_events_per_lap", "accel_after_fast_corner"),
}
CIRCUIT_ALIASES = {
    "Austin / COTA": "États-Unis",
    "Austria": "Autriche",
    "Barcelona": "Espagne",
    "Japan / Suzuka": "Japon",
    "Spa-Francorchamps": "Belgique",
    "Abu Dhabi": "Abu Dhabi",
    "Canada": "Canada",
    "Imola": "Italy – Imola",
    "Monza": "Italy – Monza",
    "Bahrain": "Bahreïn",
    "Silverstone": "Great Britain",
}


def audit_v2_matrix_readiness_v305(data: dict[str, Any] | None = None) -> dict[str, Any]:
    """Crosswalk real V174 exposures to the 18-GP game calendar without imputation."""
    if data is None:
        data = json.loads(DIAGNOSTIC_PATH.read_text(encoding="utf-8"))
    rows = data.get("circuits")
    if not isinstance(rows, list):
        raise ValueError("V305 V174 diagnostic must contain a circuits list")
    by_game_gp: dict[str, dict[str, Any]] = {}
    evidence_rows = []
    for row in rows:
        source_name = row.get("circuit")
        gp = CIRCUIT_ALIASES.get(source_name)
        if gp is None:
            continue
        if gp not in OFFICIAL_GPS:
            raise ValueError(f"V305 unexpected game GP alias: {gp}")
        if gp in by_game_gp:
            raise ValueError(f"V305 duplicate telemetry mapping for {gp}")
        by_game_gp[gp] = row
        values = {trait: row.get(field) for trait, (field, _) in TRAIT_TO_EVIDENCE.items()}
        missing = [trait for trait, value in values.items()
                   if isinstance(value, bool) or not isinstance(value, (int, float)) or value < 0]
        evidence_rows.append({
            "game_gp": gp,
            "source_circuit": source_name,
            "weather_status": row.get("weather_status"),
            "laps": row.get("laps"),
            "instrumentation_drivers_2024": row.get("drivers"),
            "median_coverage_pct": row.get("median_coverage_pct"),
            "events_per_lap": values,
            "missing_traits": missing,
            "status": "partial_exposure_evidence" if not missing else "incomplete_exposure_evidence",
        })
    missing_gps = [gp for gp in OFFICIAL_GPS if gp not in by_game_gp]
    if len(DRIVER_SCORES_V2) != 18:
        raise ValueError("V305 requires the recovered official 18-driver score set")
    if tuple(COEFFICIENTS_V2) != CHRONO_TRAITS:
        raise ValueError("V305 V2 coefficient/trait schema mismatch")

    ap_events = float(data.get("totals_11_circuits", {}).get("AP_events_per_lap_sum", 0))
    ap_opportunities = float(data.get("totals_11_circuits", {}).get("AP_slow_corner_exit_opportunities_per_lap_sum", 0))
    ap_capture_ratio = ap_events / ap_opportunities if ap_opportunities else None
    return {
        "version": VERSION,
        "coefficient_baseline": "V2",
        "coefficient_sum": sum(COEFFICIENTS_V2.values()),
        "game_driver_count": len(DRIVER_SCORES_V2),
        "game_circuit_count": len(OFFICIAL_GPS),
        "circuits_with_v174_exposure": len(by_game_gp),
        "circuits_missing_exposure": len(missing_gps),
        "missing_game_gps": missing_gps,
        "exposure_rows": evidence_rows,
        "ap_detector_events_sum_11_circuits": ap_events,
        "ap_slow_corner_exit_opportunities_sum_11_circuits": ap_opportunities,
        "ap_detector_capture_ratio": ap_capture_ratio,
        "v174_median_coverage_pct": data.get("totals_11_circuits", {}).get("median_coverage_pct"),
        "v174_telemetry_driver_role": "2024 instrumentation only; never joined to the 18 game drivers",
        "calculation_status": "BLOCKED_INCOMPLETE_18_CIRCUIT_EXPOSURE_AND_AP_EVENT_DEFINITION",
        "seconds_calculated": False,
        "missing_circuits_imputed": False,
        "production_coefficients_changed": False,
        "reason": (
            "V174 provides partial 11-circuit diagnostic exposure only; seven official GPs "
            "have no matching exposure row. Its AP active-acceleration detector captures far "
            "fewer events than slow-corner exit opportunities. V178 validates a seven-circuit "
            "subset but explicitly leaves event definitions and family normalization diagnostic. "
            "Therefore neither source supports a defensible 18x18 V2 reproduction yet."
        ),
    }


__all__ = ["VERSION", "TRAIT_TO_EVIDENCE", "audit_v2_matrix_readiness_v305"]
