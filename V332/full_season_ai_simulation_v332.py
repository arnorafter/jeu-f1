"""V332 — complete deterministic 18-GP all-team simulation using approved game modules.

This is a neutral pre-season integration run: no human team has been selected,
so all six teams use the existing public-information AI policies. It runs the
full V101/V102 race loop with V92 car potential, V253 setup penalties, V282
fuel, V287 dry tyre strategy, V318/V316 via V319, V292/V294 weather plumbing,
and V95/V96 scoring. The generated scenario is explicitly dry-only; no
unapproved intermediate/wet tyre physics or incident policy is invented.
"""
from __future__ import annotations

import argparse
import json
from dataclasses import replace
from pathlib import Path
from typing import Any

from V91.f1_integrated_race_engine_v91 import PitPlanV91
from V103.f1_safety_car_season_v103 import GrandPrixPlanV103
from V114.f1_new_game_setup_v114 import OFFICIAL_GPS, OFFICIAL_TEAMS
from V116.f1_simplified_engine_inputs_v116 import load_driver_profiles_v116
from V117.f1_season_plan_builder_v117 import build_season_plans_v117
from V120.f1_car_potential_generator_v120 import build_car_potential_matrix_v120
from V253.live_season_setup_penalty_v253 import prepare_season_plans_v253
from V254.ai_free_practice_agent_v254 import build_opponent_practice_plan_v254
from V282.tactical_profile_source_audit_v282 import apply_tactical_fuel_to_plans_v282
from V287.opponent_tyre_strategy_policy_v287 import (
    build_opponent_tyre_strategies_v287, build_v287_provider_report,
)
from V292.procedural_race_weather_v292 import generate_race_weather_v292
from V295.season_rain_integration_v295 import simulate_rain_enabled_season_v295
from V296.rain_season_dashboard_v296 import build_rain_season_dashboard_v296
from V318.driver_chronometry_frozen_v318 import build_frozen_18x18_matrix_v318
from V320.pit_lane_loss_calibration_v320 import get_pit_lane_loss_v320
from V322.engineer_setup_ranges_v322 import build_engineer_setup_ranges_v322
from V272.official_race_distance_reference_v272 import get_official_race_distance_v272
from V273.f1_season_seed_generator_v273 import generate_season_seeds_v273
from V284.tyre_strategy_binding_v284 import validate_driver_tyre_strategy_v284
from V94.f1_tyre_strategy_v94 import validate_dry_strategy_v94
from f1_race_physics_v40 import ENGINE_MODES


def _top_up_runtime_fuel_v332(
    plans: tuple[GrandPrixPlanV103, ...],
) -> tuple[tuple[GrandPrixPlanV103, ...], dict[str, Any]]:
    """Cover the exact V101/V40 configured engine-mode burn plus two reserve laps.

    V282 calculates tactical fuel targets, but V101 currently executes one shared
    PhysicsConfig for all cars and does not apply the V282 per-driver multiplier
    to physical burn. Keep V282's result as a lower bound and top up only where
    needed to avoid starting a race with less fuel than the runtime will consume.
    """
    output = []
    top_ups = 0
    maximum_top_up_kg = 0.0
    for plan in plans:
        config = plan.config
        cars = []
        for car in plan.cars:
            scheduled_burns = []
            for lap in range(1, config.race_laps + 1):
                mode = config.engine_mode_by_car_lap.get((car.car_id, lap), "Normal")
                if mode not in ENGINE_MODES:
                    raise RuntimeError(
                        f"V332 {plan.gp}/{car.profile.driver}: unknown engine mode {mode}"
                    )
                scheduled_burns.append(
                    config.physics_config.fuel_burn_kg_per_km
                    * config.circuit.lap_distance_km
                    * config.circuit.engine_load_index
                    * ENGINE_MODES[mode]
                    * config.weather.wind_factor
                )
            if not scheduled_burns or any(value <= 0 for value in scheduled_burns):
                raise RuntimeError(
                    f"V332 {plan.gp}/{car.profile.driver}: invalid runtime fuel schedule"
                )
            reserve_burn = max(scheduled_burns)
            runtime_required = sum(scheduled_burns) + 2 * reserve_burn
            safe_load = max(car.initial_fuel_kg, runtime_required)
            delta = safe_load - car.initial_fuel_kg
            if delta > 1e-9:
                top_ups += 1
                maximum_top_up_kg = max(maximum_top_up_kg, delta)
            cars.append(replace(car, initial_fuel_kg=round(safe_load, 6)))
        output.append(replace(plan, cars=tuple(cars)))
    return tuple(output), {
        "runtime_fuel_guard": "V101/V40 scheduled engine modes plus two reserve laps",
        "cars_topped_up": top_ups,
        "maximum_top_up_kg": round(maximum_top_up_kg, 6),
        "tactical_v282_target_preserved_as_minimum": True,
    }

VERSION = "V332"
SEASON_NAME = "F1-2027-INTEGRATION-BASELINE-V332"
TECHNICAL_SEED = 2027
PRACTICE_SEED = 20261226
TYRE_SEED = 20261228


def _build_base_payload_v332() -> dict[str, Any]:
    profiles = load_driver_profiles_v116()
    if len(profiles) != 18:
        raise ValueError("V332 requires the exact 18-driver V116 roster")
    seeds = generate_season_seeds_v273({
        "schema_version": 1, "season_name": SEASON_NAME, "seeds": {},
    })
    seed_by_gp = {row["gp"]: row["seed"] for row in seeds["seeds"]}
    drivers_by_team = {
        team: tuple(profile.driver for profile in profiles if profile.team == team)
        for team in OFFICIAL_TEAMS
    }
    rounds = []
    for gp in OFFICIAL_GPS:
        laps = get_official_race_distance_v272(gp)["race_laps"]
        weather = generate_race_weather_v292(
            gp, laps, seed_by_gp[gp], rain_override=False,
        )
        first = weather["timeline"][0]
        # V117 validates V94 before V332 can reach its later strategy-binding
        # stage. Supply the actual deterministic V287 decisions at this boundary
        # rather than an empty pit plan that violates the frozen two-compound rule.
        tyre_choices: dict[str, dict[str, Any]] = {}
        for team in OFFICIAL_TEAMS:
            team_choices = build_opponent_tyre_strategies_v287(
                gp, team, drivers_by_team[team], laps,
                TYRE_SEED + int(seed_by_gp[gp] % 1000003),
            )
            for driver, strategy in team_choices.items():
                tyre_choices[driver] = validate_driver_tyre_strategy_v284(
                    gp, driver, strategy, laps,
                )
        if len(tyre_choices) != 18:
            raise RuntimeError(f"V332 {gp}: V287 did not decide for all 18 drivers")
        rounds.append({
            "gp": gp,
            "race_laps": laps,
            "air_temp_c": first["air_temp_c"],
            "track_temp_c": first["track_temp_c"],
            "pit_lane_loss_s": get_pit_lane_loss_v320(gp)["pit_lane_loss_s"],
            "starting_compounds": {
                driver: strategy["starting_compound"]
                for driver, strategy in tyre_choices.items()
            },
            "pit_plans": [
                {"driver": driver, "lap": stop["lap"], "compound": stop["compound"]}
                for driver, strategy in tyre_choices.items()
                for stop in strategy["pit_stops"]
            ],
            "seed": seed_by_gp[gp],
        })
    return {
        "schema_version": 1,
        "season_name": SEASON_NAME,
        "drivers": [
            {
                "driver": profile.driver,
                "initial_fuel_kg": 0.1,
                "starting_compound": "Medium",
                "crew_skill": 70,
                "pace_variation_s": 0.0,
            }
            for profile in profiles
        ],
        "rounds": rounds,
    }


def _build_all_team_ai_setups_v332() -> tuple[dict[str, dict[str, dict[str, int]]], dict[str, Any]]:
    """Collect consistent V254 decisions for all six teams, then validate V322 fiches."""
    setups_by_gp: dict[str, dict[str, dict[str, int]]] = {}
    fiche_count = 0
    practice_run_count = 0
    repeated_decision_checks = 0
    for gp in OFFICIAL_GPS:
        by_team: dict[str, dict[str, dict[str, Any]]] = {}
        # Excluding each team in turn lets the same rival AI policy produce a
        # complete all-AI grid without assigning a fictional human team.
        for excluded_team in OFFICIAL_TEAMS:
            report = build_opponent_practice_plan_v254(
                gp, excluded_team, season=2027, seed=PRACTICE_SEED,
            )
            practice_run_count += 1
            for team_row in report["teams"]:
                team = team_row["team"]
                if team in by_team and by_team[team] != {
                    driver["driver"]: driver for driver in team_row["drivers"]
                }:
                    raise RuntimeError(
                        f"V332 V254 decisions changed with excluded-team context: {gp}/{team}"
                    )
                if team in by_team:
                    repeated_decision_checks += len(team_row["drivers"])
                else:
                    by_team[team] = {
                        driver["driver"]: driver for driver in team_row["drivers"]
                    }
        if set(by_team) != set(OFFICIAL_TEAMS):
            raise RuntimeError(f"V332 {gp}: V254 did not cover all six teams")
        selected: dict[str, dict[str, int]] = {}
        for team in OFFICIAL_TEAMS:
            if len(by_team[team]) != 3:
                raise RuntimeError(f"V332 {gp}/{team}: expected three AI drivers")
            for driver, decision in by_team[team].items():
                programs = [session["program"] for session in decision["sessions"]]
                teammate = decision["teammate_feedback_parameters"]
                fiche = build_engineer_setup_ranges_v322(
                    gp, programs, teammate, driver,
                )
                if fiche["finalized"] is not True:
                    raise RuntimeError(f"V332 {gp}/{driver}: V322 engineer fiche not finalized")
                values = decision["selected_setup"]
                bounds = {row["key"]: row for row in fiche["parameters"]}
                if set(values) != set(bounds):
                    raise RuntimeError(f"V332 {gp}/{driver}: setup parameter coverage mismatch")
                for parameter, value in values.items():
                    if not bounds[parameter]["range_min"] <= value <= bounds[parameter]["range_max"]:
                        raise RuntimeError(
                            f"V332 {gp}/{driver}: V254 choice outside V322 range for {parameter}"
                        )
                selected[driver] = dict(values)
                fiche_count += 1
        if len(selected) != 18:
            raise RuntimeError(f"V332 {gp}: expected 18 finalized setup choices")
        setups_by_gp[gp] = selected
    return setups_by_gp, {
        "practice_policy": "V254",
        "engineer_range_policy": "V322",
        "practice_runs": practice_run_count,
        "repeated_team_decision_consistency_checks": repeated_decision_checks,
        "finalized_engineer_fiches": fiche_count,
        "selected_setup_fiches": fiche_count,
        "setup_values": fiche_count * 8,
        "all_six_teams_use_public_information_ai": True,
        "hidden_optima_read": False,
        "human_team_selected": False,
    }


def _bind_all_team_dry_strategies_v332(
    plans: tuple[GrandPrixPlanV103, ...],
) -> tuple[tuple[GrandPrixPlanV103, ...], dict[str, Any]]:
    """Apply V287's existing dry-strategy policy to all 18 drivers per GP."""
    output = []
    decisions = 0
    stops = 0
    for plan in plans:
        choices: dict[str, dict[str, Any]] = {}
        for team in OFFICIAL_TEAMS:
            drivers = tuple(
                car.profile.driver for car in plan.cars if car.profile.team == team
            )
            if len(drivers) != 3:
                raise RuntimeError(f"V332 {plan.gp}/{team}: expected three drivers")
            raw = build_opponent_tyre_strategies_v287(
                plan.gp, team, drivers, plan.config.race_laps,
                TYRE_SEED + int(plan.config.seed % 1000003),
            )
            for driver, strategy in raw.items():
                choices[driver] = validate_driver_tyre_strategy_v284(
                    plan.gp, driver, strategy, plan.config.race_laps,
                )
                decisions += 1
        if len(choices) != 18:
            raise RuntimeError(f"V332 {plan.gp}: tyre policy did not cover all drivers")
        cars = tuple(
            replace(
                car,
                starting_compound=choices[car.profile.driver]["starting_compound"],
            )
            for car in plan.cars
        )
        car_by_driver = {car.profile.driver: car.car_id for car in cars}
        pit_plans = tuple(
            PitPlanV91(
                lap=stop["lap"],
                car_id=car_by_driver[driver],
                compound=stop["compound"],
            )
            for driver, strategy in choices.items()
            for stop in strategy["pit_stops"]
        )
        config = replace(plan.config, pit_plans=pit_plans)
        validate_dry_strategy_v94(cars, config)
        output.append(replace(plan, cars=cars, config=config))
        stops += len(pit_plans)
    return tuple(output), {
        "strategy_policy": "V287",
        "strategy_validation": "V284 + V94",
        "driver_gp_decisions": decisions,
        "expected_driver_gp_decisions": 18 * 18,
        "explicit_pit_stops": stops,
        "all_six_teams_use_same_baseline_policy": True,
        "strategy_is_heuristic_not_tyre_degradation_calibration": True,
        "slick_compounds_only": True,
    }


def prepare_full_season_ai_plans_v332() -> tuple[tuple[GrandPrixPlanV103, ...], dict[str, Any]]:
    """Prepare a complete dry 18-GP all-team grid from frozen sources and AI policies."""
    payload = _build_base_payload_v332()
    base_plans = build_season_plans_v117(payload)
    setups_by_gp, setup_report = _build_all_team_ai_setups_v332()
    setup_plans = prepare_season_plans_v253(
        base_plans, setups_by_gp,
        season=2027,
        weather_by_gp={gp: "DRY" for gp in OFFICIAL_GPS},
    )
    drivers = {car.profile.driver for plan in setup_plans for car in plan.cars}
    fuel_plans = apply_tactical_fuel_to_plans_v282(
        setup_plans, missing_drivers=drivers,
    )
    fuel_plans, runtime_fuel_report = _top_up_runtime_fuel_v332(fuel_plans)
    tyre_plans, tyre_report = _bind_all_team_dry_strategies_v332(fuel_plans)
    if len(tyre_plans) != 18 or tuple(plan.gp for plan in tyre_plans) != OFFICIAL_GPS:
        raise RuntimeError("V332 prepared season does not contain all 18 official GP")
    if any(len(plan.cars) != 18 for plan in tyre_plans):
        raise RuntimeError("V332 prepared season does not contain 18 cars in every GP")
    if any(not plan.config.require_setup_penalty for plan in tyre_plans):
        raise RuntimeError("V332 setup penalty gate is not active")
    if any(
        car.setup_penalty_seconds_per_lap is None or car.initial_fuel_kg <= 0
        for plan in tyre_plans for car in plan.cars
    ):
        raise RuntimeError("V332 setup penalty or tactical fuel is missing")
    if any(len(plan.config.pit_plans) == 0 for plan in tyre_plans):
        raise RuntimeError("V332 tyre strategies did not create pit stops")
    return tyre_plans, {
        "version": VERSION,
        "season_name": SEASON_NAME,
        "grand_prix_count": len(tyre_plans),
        "driver_count": 18,
        "team_count": 6,
        "car_potential_matrix_cells": len(build_car_potential_matrix_v120()),
        "driver_chronometry_matrix_cells": len(build_frozen_18x18_matrix_v318()["rows"]),
        "setup": setup_report,
        "fuel": {
            "version": "V282 + V332 runtime guard",
            "calculated_driver_count": len(drivers),
            "rule": "V282 tactical target, topped up to exact V101/V40 scheduled engine-mode burn plus two reserve laps",
            **runtime_fuel_report,
        },
        "tyres": tyre_report,
        "race_distance_source": "V272",
        "neutral_base_chrono_source": "V275",
        "pit_lane_loss_source": "V320",
        "season_seed_source": "V273",
        "safety_car_policy": (
            "V102 available; no incident/Safety Car policy injected, so no Safety Car "
            "is scheduled in this baseline scenario."
        ),
        "weather_policy": (
            "V292 deterministic climate; rain_override=False. Dry baseline only; "
            "V294 rain physics remains available for separately configured scenarios."
        ),
        "driver_integration": "V318 + V316 through V319 in the V103 race execution path",
        "vehicle_integration": "V120 frozen potential applied by V92",
        "scoring": "V95 10/6/4/3/2/1 and V96 championship aggregation",
        "simulation_scope": "all-AI baseline; no human team selected",
    }


def run_full_season_ai_simulation_v332() -> dict[str, Any]:
    """Run all 18 full races and return a V296-compatible dashboard plus provenance."""
    plans, preparation = prepare_full_season_ai_plans_v332()
    season = simulate_rain_enabled_season_v295(
        plans, rain_intensity_by_gp={}, rain_override=False,
    )
    dashboard = build_rain_season_dashboard_v296(
        season, tuple(plan.historical_reference for plan in plans),
    )
    dashboard["simulation_metadata"] = {
        "version": VERSION,
        "season_name": SEASON_NAME,
        "mode": "all_ai_baseline",
        "human_team_selected": False,
        "completed_grands_prix": season.completed_grands_prix,
        "driver_count": 18,
        "team_count": 6,
        "race_count": season.completed_grands_prix,
        "setup_fuel_tyre_weather_vehicle_driver_integration": True,
        "safety_car_events_scheduled": 0,
        "unimplemented_or_not_simulated": [
            "human-selected setup choices and player decisions",
            "dynamic incident/Safety Car policy",
            "intermediate/wet compound physics and tyre changes",
            "development and budget progression",
        ],
        "preparation": preparation,
    }
    json.dumps(dashboard, ensure_ascii=False, allow_nan=False)
    return dashboard


def main() -> None:
    parser = argparse.ArgumentParser(description="Run V332 full 18-GP all-team AI baseline")
    parser.add_argument("--output", required=True, help="Destination JSON file")
    args = parser.parse_args()
    dashboard = run_full_season_ai_simulation_v332()
    target = Path(args.output)
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(
        json.dumps(dashboard, ensure_ascii=False, indent=2, allow_nan=False),
        encoding="utf-8",
    )
    print(json.dumps({
        "version": VERSION,
        "output": str(target),
        "completed_grands_prix": dashboard["completed_grands_prix"],
        "driver_count": dashboard["simulation_metadata"]["driver_count"],
        "team_count": dashboard["simulation_metadata"]["team_count"],
    }, ensure_ascii=False))


if __name__ == "__main__":
    main()


__all__ = [
    "VERSION", "prepare_full_season_ai_plans_v332",
    "run_full_season_ai_simulation_v332",
]
