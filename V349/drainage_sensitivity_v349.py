"""V349 — exploratory sensitivity of V46 compound ranking to circuit drainage."""
from __future__ import annotations
import math
from typing import Any
from V114.f1_new_game_setup_v114 import OFFICIAL_GPS
from V348.official_distance_wet_weather_matrix_v348 import build_official_distance_wet_weather_matrix_v348
VERSION = "V349"
DRAINAGE_LEVELS = {"low": 0.25, "reference": 0.50, "high": 0.75}

class DrainageSensitivityErrorV349(ValueError):
    """Invalid drainage sensitivity input or inconsistent scenario output."""

def _ranking_row(lap: dict[str, Any]) -> tuple[float, str, tuple[str, ...]]:
    rows = lap.get("research_compound_ranking")
    if not isinstance(rows, list) or not rows:
        raise DrainageSensitivityErrorV349("missing compound ranking in V344 lap")
    effective = rows[0].get("effective_water")
    if isinstance(effective, bool) or not isinstance(effective, (int, float)) or not math.isfinite(effective):
        raise DrainageSensitivityErrorV349("invalid effective water value")
    if any(row.get("effective_water") != effective for row in rows):
        raise DrainageSensitivityErrorV349("compound rows disagree on effective water")
    order = tuple(row.get("compound") for row in sorted(rows, key=lambda row: row.get("research_rank", 999)))
    if any(not isinstance(name, str) for name in order):
        raise DrainageSensitivityErrorV349("invalid compound order")
    return float(effective), order[0], order

def build_drainage_sensitivity_v349(*, seed: int | str) -> dict[str, Any]:
    """Compare low/high drainage inputs with a 0.50 reference, at V272 race distances."""
    matrices = {}
    for label, value in DRAINAGE_LEVELS.items():
        matrices[label] = build_official_distance_wet_weather_matrix_v348(
            seed=seed, circuit_drainage_by_gp={gp: value for gp in OFFICIAL_GPS}
        )
    baseline = matrices["reference"]["scenario_matrix"]["reports_by_gp"]
    comparisons = []
    for label in ("low", "high"):
        changed_best_total = 0
        changed_order_total = 0
        lap_total = 0
        effective_delta_total = 0.0
        for gp in OFFICIAL_GPS:
            for profile in matrices[label]["scenario_matrix"]["scenario_profile_names"]:
                ref_laps = baseline[gp][profile]["laps"]
                test_laps = matrices[label]["scenario_matrix"]["reports_by_gp"][gp][profile]["laps"]
                if len(ref_laps) != len(test_laps):
                    raise DrainageSensitivityErrorV349(f"{gp}/{profile}: lap count mismatch")
                best_changes = order_changes = 0
                delta_sum = 0.0
                for ref, test in zip(ref_laps, test_laps):
                    if ref.get("research_water_state") != test.get("research_water_state"):
                        raise DrainageSensitivityErrorV349(
                            f"{gp}/{profile}: drainage changed retained-water state"
                        )
                    ref_eff, ref_best, ref_order = _ranking_row(ref)
                    test_eff, test_best, test_order = _ranking_row(test)
                    delta_sum += abs(test_eff - ref_eff)
                    best_changes += int(test_best != ref_best)
                    order_changes += int(test_order != ref_order)
                count = len(ref_laps)
                comparisons.append({
                    "gp": gp, "profile": profile, "drainage_level": label,
                    "drainage_value": DRAINAGE_LEVELS[label], "reference_drainage_value": 0.50,
                    "lap_count": count, "best_compound_change_laps": best_changes,
                    "full_compound_order_change_laps": order_changes,
                    "mean_abs_effective_water_delta": round(delta_sum / count, 6),
                    "retained_water_state_unchanged": True,
                })
                changed_best_total += best_changes
                changed_order_total += order_changes
                lap_total += count
                effective_delta_total += delta_sum
        profile_summaries = {}
        for profile in matrices[label]["scenario_matrix"]["scenario_profile_names"]:
            rows = [r for r in comparisons if r["drainage_level"] == label and r["profile"] == profile]
            profile_summaries[profile] = {
                "gp_comparison_count": len(rows),
                "total_laps": sum(r["lap_count"] for r in rows),
                "best_compound_change_laps": sum(r["best_compound_change_laps"] for r in rows),
                "full_compound_order_change_laps": sum(r["full_compound_order_change_laps"] for r in rows),
                "mean_abs_effective_water_delta": round(
                    sum(r["mean_abs_effective_water_delta"] for r in rows) / len(rows), 6
                ),
            }
        matrices[label] = {
            "drainage_value": DRAINAGE_LEVELS[label],
            "comparison_count": sum(r["drainage_level"] == label for r in comparisons),
            "total_laps": lap_total,
            "best_compound_change_laps": changed_best_total,
            "full_compound_order_change_laps": changed_order_total,
            "mean_abs_effective_water_delta": round(effective_delta_total / lap_total, 6),
            "profile_summaries": profile_summaries,
        }
    return {
        "version": VERSION, "source_version": "V348", "seed": seed,
        "official_gp_count": 18, "profile_count": 4,
        "drainage_levels": dict(DRAINAGE_LEVELS),
        "comparison_count": len(comparisons), "comparisons": comparisons,
        "sensitivity_summaries": matrices,
        "interpretation": (
            "Controlled sensitivity only. Drainage values are test inputs, not measured "
            "circuit properties or approved game rules. V46 compound ranking is exploratory."
        ),
        "research_only": True, "research_coefficients_promoted_to_game_rules": False,
        "approved_v255_windows_modified": False, "production_race_engine_modified": False,
        "race_chronometry_or_tyre_wear_calculated": False,
    }

__all__ = ["VERSION", "DRAINAGE_LEVELS", "DrainageSensitivityErrorV349",
           "build_drainage_sensitivity_v349"]
