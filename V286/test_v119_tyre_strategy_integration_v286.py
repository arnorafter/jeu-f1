from V114.f1_new_game_setup_v114 import OFFICIAL_GPS
from V116.f1_simplified_engine_inputs_v116 import load_driver_profiles_v116
from V119.f1_season_launcher_v119 import prepare_season_plans_v119
from V287.opponent_tyre_strategy_policy_v287 import build_opponent_tyre_strategies_v287
from fixtures_v117 import synthetic_complete_input


PARAMETERS = (
    "front_wing", "rear_wing", "ride_height", "engine_race_mode",
    "engine_qualifying_mode", "suspension", "brake_balance", "differential",
)


def complete_payload():
    payload = synthetic_complete_input()
    payload["player_team"] = "Ferrari"
    payload["opponent_ai_seed"] = 2027
    player_drivers = tuple(
        profile.driver for profile in load_driver_profiles_v116()
        if profile.team == "Ferrari"
    )
    payload["player_setups_by_gp"] = {
        gp: {driver: {parameter: 50 for parameter in PARAMETERS} for driver in player_drivers}
        for gp in OFFICIAL_GPS
    }
    payload["engineer_setup_ranges_by_gp_driver"] = {
        gp: {
            driver: {
                "finalized": True, "gp": gp, "driver": driver,
                "parameters": {
                    parameter: {"range_min": 40, "range_max": 60}
                    for parameter in PARAMETERS
                },
            }
            for driver in player_drivers
        }
        for gp in OFFICIAL_GPS
    }
    payload["player_tyre_strategies_by_gp"] = {
        gp: {
            driver: {"starting_compound": "Soft",
                     "pit_stops": [{"lap": 2, "compound": "Hard"}]}
            for driver in player_drivers
        }
        for gp in OFFICIAL_GPS
    }
    return payload, player_drivers


def explicit_ai_tyre_policy(gp, team, drivers, race_laps, seed):
    return {
        driver: {"starting_compound": "Medium",
                 "pit_stops": [{"lap": 2, "compound": "Hard"}]}
        for driver in drivers
    }


def test_v119_fails_closed_when_rival_tyre_policy_is_not_injected():
    payload, _ = complete_payload()
    try:
        prepare_season_plans_v119(payload)
    except ValueError as error:
        assert "explicit rival tyre-strategy provider" in str(error)
    else:
        raise AssertionError("V119 must not invent rival pit laps or compounds")


def test_v119_composes_player_and_five_rival_strategies_after_v257():
    payload, player_drivers = complete_payload()
    plans, report = prepare_season_plans_v119(
        payload, opponent_tyre_strategy_provider=explicit_ai_tyre_policy
    )
    assert len(plans) == 18
    assert report["tyre_strategy"]["version"] == "V286"
    assert report["tyre_strategy"]["driver_decisions"] == 324
    assert report["tyre_strategy"]["opponent_team_policy_calls"] == 90
    assert report["tyre_strategy"]["opponent_driver_decisions"] == 270
    assert report["fuel_calculated_driver_count"] == 0
    assert all(len(plan.cars) == 18 for plan in plans)
    assert all(len(plan.config.pit_plans) == 18 for plan in plans)
    for plan in plans:
        player = [car for car in plan.cars if car.profile.driver in player_drivers]
        rivals = [car for car in plan.cars if car.profile.driver not in player_drivers]
        assert all(car.starting_compound == "Soft" for car in player)
        assert all(car.starting_compound == "Medium" for car in rivals)
        assert all(car.setup_penalty_seconds_per_lap is not None for car in plan.cars)
    assert plans[0].config.weather.rain_intensity == 0
    assert plans[0].config.pit_lane_loss_s == 18.0


def test_v119_composes_the_installed_v287_production_baseline_policy():
    payload, player_drivers = complete_payload()
    plans, report = prepare_season_plans_v119(
        payload, opponent_tyre_strategy_provider=build_opponent_tyre_strategies_v287
    )
    assert report["tyre_strategy"]["version"] == "V286"
    assert report["tyre_strategy"]["driver_decisions"] == 324
    assert report["tyre_strategy"]["opponent_team_policy_calls"] == 90
    assert report["tyre_strategy"]["opponent_driver_decisions"] == 270
    assert all(len(plan.config.pit_plans) > 0 for plan in plans)
    assert all(
        len({car.starting_compound for car in plan.cars} | {
            pit.compound for pit in plan.config.pit_plans
        }) >= 2
        for plan in plans
    )
