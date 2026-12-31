"""V330 — deterministic 18-driver comparison across ten official Grand Prix."""
from __future__ import annotations
from typing import Sequence
from V114.f1_new_game_setup_v114 import OFFICIAL_GPS
from V318.driver_chronometry_frozen_v318 import build_frozen_18x18_matrix_v318

VERSION = "V330"
DEFAULT_TEN_GPS = tuple(OFFICIAL_GPS[:10])

def run_driver_ten_gp_comparison_v330(gps: Sequence[str] = DEFAULT_TEN_GPS):
    selected = tuple(gps)
    if len(selected) != 10 or len(set(selected)) != 10:
        raise ValueError("V330 comparison requires exactly ten unique official Grand Prix")
    if any(gp not in OFFICIAL_GPS for gp in selected):
        raise ValueError("V330 comparison contains a non-official Grand Prix")
    matrix = build_frozen_18x18_matrix_v318()
    selected_rows = [
        {**row, "baseline_driver_delta_s_per_lap": 0.0}
        for row in matrix["rows"] if row["gp"] in selected
    ]
    expected_drivers = {row["driver"] for row in matrix["season_totals"]}
    expected_pairs = {(driver, gp) for driver in expected_drivers for gp in selected}
    observed_pairs = {(row["driver"], row["gp"]) for row in selected_rows}
    if (
        len(expected_drivers) != 18
        or len(selected_rows) != 180
        or len(observed_pairs) != 180
        or observed_pairs != expected_pairs
    ):
        raise RuntimeError("V330 comparison matrix must contain each of 18 drivers exactly once for each selected GP")
    totals = []
    for driver in matrix["season_totals"]:
        driver_rows = [row for row in selected_rows if row["driver"] == driver["driver"]]
        totals.append({
            "driver": driver["driver"],
            "cumulative_driver_delta_s": sum(row["total_driver_delta_s_per_lap"] for row in driver_rows),
            "mean_driver_delta_s_per_lap": sum(row["total_driver_delta_s_per_lap"] for row in driver_rows) / 10.0,
            "chronometry_component_s": sum(row["chrono_delta_s_per_lap"] for row in driver_rows),
            "affinity_component_s": sum(row["affinity_delta_s_per_lap"] for row in driver_rows),
        })
    totals.sort(key=lambda row: row["cumulative_driver_delta_s"])
    spread = totals[-1]["cumulative_driver_delta_s"] - totals[0]["cumulative_driver_delta_s"]
    return {
        "version": VERSION,
        "source_calibration": "V318",
        "affinity_source": "V316",
        "comparison_type": "deterministic_per_lap_chronometry_not_full_race_classification",
        "gp_count": 10,
        "gps": list(selected),
        "driver_count": 18,
        "driver_gp_row_count": len(selected_rows),
        "rows": selected_rows,
        "ranking": totals,
        "best_driver": totals[0]["driver"],
        "worst_driver": totals[-1]["driver"],
        "ten_gp_cumulative_spread_s": spread,
        "mean_spread_s_per_gp": spread / 10.0,
        "rules_unchanged": True,
    }

__all__ = ["VERSION", "DEFAULT_TEN_GPS", "run_driver_ten_gp_comparison_v330"]
