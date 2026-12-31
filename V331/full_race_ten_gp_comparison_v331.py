"""V331 — paired ten-GP comparison through the complete V103 race engine.

The baseline and calibrated runs share identical V117 plans, vehicle potential,
weather, tyres, pit plans, Safety Car plans and random seeds. Only the V318/V316
driver layer differs. Inputs must be a complete explicit V117 season payload;
this module never invents missing race inputs.
"""
from __future__ import annotations

from typing import Any, Sequence

from f1_integrated_race_v93 import IntegratedRaceV93
from f1_race_classification_v95 import classify_race_v95
from f1_season_championship_v96 import build_season_championship_v96
from f1_tyre_strategy_v94 import validate_dry_strategy_v94
from V92.f1_vehicle_potential_v92 import prepare_grid_v92
from V102.f1_safety_car_live_plan_v102 import run_planned_safety_car_race_v102
from V114.f1_new_game_setup_v114 import OFFICIAL_GPS
from V117.f1_season_plan_builder_v117 import build_season_plans_v117
from V319.frozen_driver_grid_bridge_v319 import apply_frozen_driver_chronometry_to_grid_v319

VERSION = "V331"
DEFAULT_TEN_GPS = tuple(OFFICIAL_GPS[:10])


def _classification_rows(classified):
    return {
        row.driver: {
            "driver": row.driver,
            "team": row.team,
            "position": row.position,
            "elapsed_s": row.elapsed_s,
            "points": row.points,
        }
        for row in classified.classification
    }


def run_full_race_ten_gp_comparison_v331(
    payload: Any, gps: Sequence[str] = DEFAULT_TEN_GPS,
) -> dict[str, Any]:
    """Run paired baseline/calibrated full races for 18 drivers over ten GP."""
    selected = tuple(gps)
    if len(selected) != 10 or len(set(selected)) != 10:
        raise ValueError("V331 comparison requires exactly ten unique official Grand Prix")
    if any(gp not in OFFICIAL_GPS for gp in selected):
        raise ValueError("V331 comparison contains a non-official Grand Prix")

    # V117 is the fail-closed gate for the complete 18-GP input payload.
    plans = build_season_plans_v117(payload)
    by_gp = {plan.gp: plan for plan in plans}
    baseline_results = []
    calibrated_results = []
    gp_reports = []
    driver_rows = []

    for gp in selected:
        plan = by_gp[gp]
        prepared = prepare_grid_v92(plan.cars, gp)
        tyre_allocation = validate_dry_strategy_v94(plan.cars, plan.config)

        baseline_live = run_planned_safety_car_race_v102(
            prepared.cars, plan.config, plan.safety_car_plan
        )
        baseline_classified = classify_race_v95(IntegratedRaceV93(
            gp, baseline_live.race, prepared.potentials, tyre_allocation
        ))

        calibrated_cars, chrono_report = apply_frozen_driver_chronometry_to_grid_v319(
            prepared.cars, gp
        )
        calibrated_live = run_planned_safety_car_race_v102(
            calibrated_cars, plan.config, plan.safety_car_plan
        )
        calibrated_classified = classify_race_v95(IntegratedRaceV93(
            gp, calibrated_live.race, prepared.potentials, tyre_allocation
        ))

        baseline_by_driver = _classification_rows(baseline_classified)
        calibrated_by_driver = _classification_rows(calibrated_classified)
        if set(baseline_by_driver) != set(calibrated_by_driver) or len(baseline_by_driver) != 18:
            raise RuntimeError(f"V331 {gp}: baseline/calibrated driver roster mismatch")

        gp_position_changes = 0
        gp_points_delta = 0.0
        for driver in sorted(baseline_by_driver):
            before = baseline_by_driver[driver]
            after = calibrated_by_driver[driver]
            position_delta = before["position"] - after["position"]
            points_delta = after["points"] - before["points"]
            gp_position_changes += position_delta != 0
            gp_points_delta += points_delta
            driver_rows.append({
                "gp": gp,
                "driver": driver,
                "team": after["team"],
                "baseline_position": before["position"],
                "calibrated_position": after["position"],
                "position_gain": position_delta,
                "baseline_elapsed_s": before["elapsed_s"],
                "calibrated_elapsed_s": after["elapsed_s"],
                "elapsed_delta_s": after["elapsed_s"] - before["elapsed_s"],
                "baseline_points": before["points"],
                "calibrated_points": after["points"],
                "points_delta": points_delta,
            })

        baseline_results.append((gp, baseline_classified))
        calibrated_results.append((gp, calibrated_classified))
        gp_reports.append({
            "gp": gp,
            "race_laps": plan.config.race_laps,
            "safety_car_enabled": plan.safety_car_plan is not None,
            "driver_count": 18,
            "baseline_classification": list(baseline_by_driver.values()),
            "calibrated_classification": list(calibrated_by_driver.values()),
            "drivers_with_position_change": gp_position_changes,
            "net_points_delta": gp_points_delta,
            "driver_chronometry_report": chrono_report,
        })

    baseline_championship = build_season_championship_v96(baseline_results)
    calibrated_championship = build_season_championship_v96(calibrated_results)
    baseline_points = {row.driver: row.points for row in baseline_championship.drivers}
    calibrated_points = {row.driver: row.points for row in calibrated_championship.drivers}
    championship_delta = [
        {"driver": driver, "baseline_points": baseline_points[driver],
         "calibrated_points": calibrated_points[driver],
         "points_delta": calibrated_points[driver] - baseline_points[driver]}
        for driver in sorted(baseline_points)
    ]
    championship_delta.sort(key=lambda row: (-row["calibrated_points"], row["driver"]))

    return {
        "version": VERSION,
        "comparison_type": "paired_full_race_engine_simulation",
        "input_contract": "complete_explicit_V117_season_payload",
        "baseline": "V92 vehicle potential + V94 tyre validation + V102 race engine + V95 points",
        "calibrated": "same inputs plus V318 driver chronometry and V316 circuit affinity via V319",
        "gp_count": 10,
        "gps": list(selected),
        "driver_count": 18,
        "race_count": 20,
        "driver_gp_row_count": len(driver_rows),
        "rows": driver_rows,
        "grand_prix_reports": gp_reports,
        "baseline_championship": [
            {"rank": row.rank, "driver": row.driver, "team": row.team,
             "points": row.points, "race_starts": row.race_starts}
            for row in baseline_championship.drivers
        ],
        "calibrated_championship": [
            {"rank": row.rank, "driver": row.driver, "team": row.team,
             "points": row.points, "race_starts": row.race_starts}
            for row in calibrated_championship.drivers
        ],
        "championship_points_delta": championship_delta,
        "rules_unchanged": True,
        "synthetic_inputs": bool(payload.get("_test_fixture_synthetic", False)),
    }


__all__ = ["VERSION", "DEFAULT_TEN_GPS", "run_full_race_ten_gp_comparison_v331"]
