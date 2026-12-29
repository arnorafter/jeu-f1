"""V314 — opt-in bridge for candidate V2 per-lap driver chronometry.

V310 circuit event exposures remain diagnostic. The bridge is therefore
explicitly opt-in and reports provenance; it never changes scores or
coefficients and is not enabled by default in the live race.
"""
from __future__ import annotations
from dataclasses import replace
from math import isfinite
from typing import Any, Sequence
from V114.f1_new_game_setup_v114 import OFFICIAL_GPS
from V311.pilot_circuit_chrono_matrix_v311 import build_pilot_circuit_matrix_v311
from V310.build_exposure_matrix_v310 import build_complete_18_gp_exposure_matrix_v310

VERSION = "V314"

def apply_driver_chronometry_to_grid_v314(cars: Sequence[Any], gp: str, *, matrix: dict[str, Any] | None = None):
    """Apply exactly one candidate V311 per-lap delta to each prepared car."""
    if gp not in OFFICIAL_GPS:
        raise ValueError(f"V314 unknown official Grand Prix: {gp!r}")
    if not isinstance(cars, (tuple, list)) or len(cars) != 18:
        raise ValueError("V314 requires exactly 18 prepared race cars")
    source = matrix or build_pilot_circuit_matrix_v311()
    if source.get("version") != "V311" or source.get("pilot_circuit_row_count") != 324:
        raise ValueError("V314 requires the complete V311 18 x 18 diagnostic matrix")
    exposure = build_complete_18_gp_exposure_matrix_v310()
    circuit_rows = exposure.get("per_circuit", [])
    exposure_by_gp = {row.get("official_gp"): row for row in circuit_rows}
    circuit_exposure = exposure_by_gp.get(gp)
    if circuit_exposure is None:
        raise ValueError(f"V314 missing V310 circuit exposure for {gp}")
    weather_status = circuit_exposure.get("weather_status")
    if weather_status not in ("verified_dry", "verified_dry_selected_laps"):
        raise ValueError(
            f"V314 refuses {gp}: V310 exposure weather status is {weather_status!r}; "
            "only verified-dry circuit exposure can be applied"
        )
    rows = source.get("pilot_circuit_chrono_matrix")
    if not isinstance(rows, list) or len(rows) != 324:
        raise ValueError("V314 V311 matrix rows are incomplete")
    by_key = {}
    for row in rows:
        key = (row.get("driver"), row.get("game_gp"))
        if key in by_key:
            raise ValueError(f"V314 duplicate V311 pilot-GP row: {key}")
        delta = row.get("gp_cumulative_delta_s")
        if isinstance(delta, bool) or not isinstance(delta, (int, float)) or not isfinite(delta):
            raise ValueError(f"V314 invalid per-lap delta for {key}")
        by_key[key] = float(delta)
    output, applied, seen = [], [], set()
    for car in cars:
        driver = getattr(getattr(car, "profile", None), "driver", None)
        if not isinstance(driver, str) or not driver or driver in seen:
            raise ValueError("V314 requires 18 unique named official drivers")
        seen.add(driver)
        key = (driver, gp)
        if key not in by_key:
            raise ValueError(f"V314 missing V311 pilot-GP contribution: {key}")
        base = getattr(car, "base_lap_time_s", None)
        if isinstance(base, bool) or not isinstance(base, (int, float)) or not isfinite(base):
            raise ValueError(f"V314 invalid base lap time for {driver}")
        delta = by_key[key]
        output.append(replace(car, base_lap_time_s=float(base) + delta))
        applied.append({"driver": driver, "gp": gp, "base_lap_time_s": float(base),
                        "driver_delta_s_per_lap": delta,
                        "adjusted_base_lap_time_s": float(base) + delta})
    if len(seen) != 18:
        raise ValueError("V314 did not cover all 18 unique drivers")
    return tuple(output), {
        "version": VERSION, "source_version": "V311",
        "exposure_source": "V310 diagnostic median classified events per lap",
        "coefficient_version": "V2", "gp": gp, "weather_status": weather_status, "driver_count": 18,
        "applied_once_to_base_lap_time": True, "per_lap_effect": True,
        "diagnostic_exposure_only": True, "explicit_opt_in_required": True,
        "frozen_scores_and_coefficients_modified": False, "drivers": applied,
    }

__all__ = ["VERSION", "apply_driver_chronometry_to_grid_v314"]
