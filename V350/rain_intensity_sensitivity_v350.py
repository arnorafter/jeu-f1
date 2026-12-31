"""V350 — exploratory sensitivity to rain-intensity scaling.

Runs the four V346 profiles at V272 race distances with identical random
weather seeds and unchanged timing, temperature, wind and drainage inputs.
Only explicit rain intensity is scaled. This is a research experiment.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

from V114.f1_new_game_setup_v114 import OFFICIAL_GPS
from V272.official_race_distance_reference_v272 import get_official_race_distance_v272
from V344.wet_weather_research_v344 import simulate_wet_weather_scenario_v344
from V346.wet_weather_scenario_matrix_v346 import (
    SCENARIO_PROFILES,
    build_scenario_inputs_v346,
)

VERSION = "V350"
INTENSITY_FACTORS = {"low": 0.80, "reference": 1.00, "high": 1.10}
REFERENCE_DRAINAGE = 0.50


class RainIntensitySensitivityErrorV350(ValueError):
    """Invalid or inconsistent rain-intensity sensitivity scenario."""


def _lap_metrics(report: dict[str, Any]) -> list[dict[str, Any]]:
    rows = report.get("laps")
    if not isinstance(rows, list) or not rows:
        raise RainIntensitySensitivityErrorV350("scenario has no lap rows")
    result = []
    for lap in rows:
        ranking = lap.get("research_compound_ranking")
        if not isinstance(ranking, list) or not ranking:
            raise RainIntensitySensitivityErrorV350("missing V46 compound ranking")
        water_values = [row.get("effective_water") for row in ranking]
        if any(value != water_values[0] for value in water_values):
            raise RainIntensitySensitivityErrorV350("compound rows disagree on effective water")
        ordered = tuple(
            row.get("compound")
            for row in sorted(ranking, key=lambda row: row.get("research_rank", 999))
        )
        result.append({
            "rainfall": lap.get("rainfall"),
            "rain_intensity": lap.get("rain_intensity"),
            "water_state": lap.get("research_water_state"),
            "effective_water": water_values[0],
            "best_compound": ordered[0],
            "compound_order": ordered,
            "v255_candidates": tuple(lap.get("approved_v255_window_candidates", [])),
        })
    return result


def build_rain_intensity_sensitivity_v350(*, seed: int | str) -> dict[str, Any]:
    """Compare 0.8x and 1.1x rain intensity with 1.0x on 18 × 4 race profiles."""
    references = {gp: get_official_race_distance_v272(gp) for gp in OFFICIAL_GPS}
    comparisons: list[dict[str, Any]] = []

    for gp in OFFICIAL_GPS:
        race_laps = references[gp]["race_laps"]
        if type(race_laps) is not int or race_laps < 4:
            raise RainIntensitySensitivityErrorV350(f"{gp}: invalid V272 race lap reference")
        for profile_name in SCENARIO_PROFILES:
            inputs = build_scenario_inputs_v346(profile_name, race_laps)
            # Same seed at all three levels holds V292 temperature timelines constant.
            reports = {}
            for level, factor in INTENSITY_FACTORS.items():
                scaled_rain = {
                    lap: intensity * factor
                    for lap, intensity in inputs["rain_intensity_by_lap"].items()
                }
                if any(not 0.0 <= value <= 1.0 for value in scaled_rain.values()):
                    raise RainIntensitySensitivityErrorV350(
                        f"{gp}/{profile_name}/{level}: scaled rain outside 0..1"
                    )
                reports[level] = simulate_wet_weather_scenario_v344(
                    gp,
                    seed=f"{seed}|{gp}|{profile_name}",
                    race_laps=race_laps,
                    rain_intensity_by_lap=scaled_rain,
                    wind_drying_by_lap=inputs["wind_drying_by_lap"],
                    circuit_drainage=REFERENCE_DRAINAGE,
                    initial_water=inputs["initial_water"],
                )

            ref = _lap_metrics(reports["reference"])
            for level in ("low", "high"):
                test = _lap_metrics(reports[level])
                if len(ref) != race_laps or len(test) != race_laps:
                    raise RainIntensitySensitivityErrorV350(
                        f"{gp}/{profile_name}/{level}: lap count mismatch"
                    )
                if [x["rainfall"] for x in ref] != [x["rainfall"] for x in test]:
                    raise RainIntensitySensitivityErrorV350(
                        f"{gp}/{profile_name}/{level}: rain timing changed during intensity scaling"
                    )
                if [r["track_temp_c"] for r in reports["reference"]["laps"]] != [
                    r["track_temp_c"] for r in reports[level]["laps"]
                ]:
                    raise RainIntensitySensitivityErrorV350(
                        f"{gp}/{profile_name}/{level}: temperature timeline changed"
                    )
                water_delta = [
                    abs(float(b["water_state"]) - float(a["water_state"]))
                    for a, b in zip(ref, test)
                ]
                effective_delta = [
                    abs(float(b["effective_water"]) - float(a["effective_water"]))
                    for a, b in zip(ref, test)
                ]
                comparisons.append({
                    "gp": gp,
                    "profile": profile_name,
                    "intensity_level": level,
                    "intensity_factor": INTENSITY_FACTORS[level],
                    "reference_factor": 1.0,
                    "lap_count": race_laps,
                    "rain_timing_unchanged": True,
                    "temperature_timeline_unchanged": True,
                    "rain_intensity_changed_laps": sum(
                        abs(float(a["rain_intensity"]) - float(b["rain_intensity"])) > 1e-12
                        for a, b in zip(ref, test)
                    ),
                    "mean_abs_water_state_delta": round(sum(water_delta) / race_laps, 6),
                    "max_abs_water_state_delta": round(max(water_delta), 6),
                    "mean_abs_effective_water_delta": round(sum(effective_delta) / race_laps, 6),
                    "best_compound_change_laps": sum(
                        a["best_compound"] != b["best_compound"] for a, b in zip(ref, test)
                    ),
                    "full_compound_order_change_laps": sum(
                        a["compound_order"] != b["compound_order"] for a, b in zip(ref, test)
                    ),
                    "v255_candidate_change_laps": sum(
                        a["v255_candidates"] != b["v255_candidates"] for a, b in zip(ref, test)
                    ),
                })

    summaries = {}
    for level in ("low", "high"):
        rows = [row for row in comparisons if row["intensity_level"] == level]
        total_laps = sum(row["lap_count"] for row in rows)
        summaries[level] = {
            "comparison_count": len(rows),
            "total_laps": total_laps,
            "mean_abs_water_state_delta": round(
                sum(row["mean_abs_water_state_delta"] * row["lap_count"] for row in rows) / total_laps, 6
            ),
            "mean_abs_effective_water_delta": round(
                sum(row["mean_abs_effective_water_delta"] * row["lap_count"] for row in rows) / total_laps, 6
            ),
            "best_compound_change_laps": sum(row["best_compound_change_laps"] for row in rows),
            "full_compound_order_change_laps": sum(row["full_compound_order_change_laps"] for row in rows),
            "v255_candidate_change_laps": sum(row["v255_candidate_change_laps"] for row in rows),
        }
    profile_summaries = {}
    for profile in SCENARIO_PROFILES:
        profile_summaries[profile] = {}
        for level in ("low", "high"):
            rows = [
                row for row in comparisons
                if row["profile"] == profile and row["intensity_level"] == level
            ]
            profile_summaries[profile][level] = {
                "gp_comparison_count": len(rows),
                "total_laps": sum(row["lap_count"] for row in rows),
                "best_compound_change_laps": sum(row["best_compound_change_laps"] for row in rows),
                "full_compound_order_change_laps": sum(row["full_compound_order_change_laps"] for row in rows),
                "v255_candidate_change_laps": sum(row["v255_candidate_change_laps"] for row in rows),
            }

    return {
        "version": VERSION,
        "source_versions": ["V344", "V346", "V272"],
        "seed": seed,
        "official_gp_count": len(OFFICIAL_GPS),
        "profile_count": len(SCENARIO_PROFILES),
        "intensity_factors": dict(INTENSITY_FACTORS),
        "reference_drainage": REFERENCE_DRAINAGE,
        "comparison_count": len(comparisons),
        "comparisons": comparisons,
        "sensitivity_summaries": summaries,
        "profile_summaries": profile_summaries,
        "method": "Scale explicit per-lap rain intensity only; hold rain timing, V292 temperature seed, wind, initial water, drainage and race distance constant.",
        "interpretation": "Controlled sensitivity only. It does not calibrate rainfall physics or validate V46 coefficients.",
        "research_only": True,
        "research_coefficients_promoted_to_game_rules": False,
        "approved_v255_windows_modified": False,
        "production_race_engine_modified": False,
        "race_chronometry_or_tyre_wear_calculated": False,
    }


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--seed", default="V350-2026-12-31")
    parser.add_argument("--output", type=Path, default=Path("V350/rain_intensity_sensitivity_v350.json"))
    args = parser.parse_args()
    result = build_rain_intensity_sensitivity_v350(seed=args.seed)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(result["sensitivity_summaries"], ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())


__all__ = ["VERSION", "INTENSITY_FACTORS", "REFERENCE_DRAINAGE",
           "RainIntensitySensitivityErrorV350", "build_rain_intensity_sensitivity_v350"]
